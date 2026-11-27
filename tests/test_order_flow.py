import unittest
from unittest.mock import patch

from database.models import Customer, Order
from workflows.graph import extract_order_number, process_message


class OrderNumberExtractionTests(unittest.TestCase):
    def test_extracts_labelled_order_number(self):
        self.assertEqual(
            extract_order_number("Order #TW-ORD-0005", ""),
            "TW-ORD-0005",
        )

    def test_extracts_order_number_from_body(self):
        self.assertEqual(
            extract_order_number("", "My order number is TW-ORD-0005."),
            "TW-ORD-0005",
        )

    def test_ignores_order_references_without_a_number(self):
        self.assertIsNone(extract_order_number("Question about order status", ""))


class OrderFlowTests(unittest.TestCase):
    @patch("workflows.graph.is_processed", return_value=False)
    @patch("workflows.graph.classify_email", return_value={
        "category": "order_status",
        "summary": "Customer asks for an order update.",
        "needs_human": False,
    })
    @patch("workflows.graph.find_order_by_number")
    @patch("workflows.graph.search_products", return_value=[])
    @patch("workflows.graph.draft_reply", return_value={
        "reply": "Here is your order update.",
        "needs_human": False,
    })
    def test_looks_up_order_number_and_verifies_matching_sender(
        self, draft_reply, search_products, find_order_by_number,
        classify_email, is_processed,
    ):
        customer = Customer(id="customer-id", name="A Customer", email="a@example.com")
        order = Order(
            id="TW-ORD-0005",
            customer_id=customer.id,
            product="Wireless mouse x1",
            status="shipped",
            order_date="2026-11-26",
            estimated_delivery="2026-11-30",
            tracking_number="TRACK-1",
            amount=999.0,
        )
        find_order_by_number.return_value = (customer, order)

        state = process_message({
            "id": "message-id",
            "from_email": customer.email,
            "subject": "Order #TW-ORD-0005 status",
            "body": "",
        })

        find_order_by_number.assert_called_once_with("TW-ORD-0005")
        self.assertEqual(state.orders[0]["id"], "TW-ORD-0005")
        self.assertEqual(state.order_number, "TW-ORD-0005")
        self.assertEqual(state.outcome, "preview")
        draft_reply.assert_called_once()

    @patch("workflows.graph.is_processed", return_value=False)
    @patch("workflows.graph.classify_email", return_value={
        "category": "order_status",
        "summary": "Customer asks for an order update.",
        "needs_human": False,
    })
    @patch("workflows.graph.find_order_by_number")
    @patch("workflows.graph.search_products", return_value=[])
    @patch("workflows.graph.draft_reply", return_value={
        "reply": "Here is your order update.",
        "needs_human": False,
    })
    @patch("workflows.graph.record_message")
    @patch("workflows.graph.record_ticket")
    @patch("workflows.graph.send_reply")
    def test_does_not_send_when_order_number_is_unverified(
        self, send_reply, record_ticket, record_message, draft_reply,
        search_products, find_order_by_number, classify_email, is_processed,
    ):
        customer = Customer(id="customer-id", name="A Customer", email="owner@example.com")
        order = Order(
            id="TW-ORD-0005",
            customer_id=customer.id,
            product="Wireless mouse x1",
            status="shipped",
            order_date="2026-11-26",
            estimated_delivery="2026-11-30",
            tracking_number="TRACK-1",
            amount=999.0,
        )
        find_order_by_number.return_value = (customer, order)

        state = process_message({
            "id": "message-id",
            "from_email": "stranger@example.com",
            "subject": "Order #TW-ORD-0005 status",
            "body": "",
        }, send=True)

        self.assertEqual(state.outcome, "needs_human")
        self.assertIn("could not be verified", state.reason)
        self.assertEqual(state.matched_order["id"], "TW-ORD-0005")
        self.assertEqual(state.orders, [])
        send_reply.assert_not_called()
        draft_reply.assert_called_once()
        self.assertEqual(draft_reply.call_args.kwargs["orders"], [])
        record_ticket.assert_called_once()
        record_message.assert_called_once()


if __name__ == "__main__":
    unittest.main()
