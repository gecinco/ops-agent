import unittest
from unittest.mock import patch
from ops_agent import agent as p


def call(name):
    return {"role":"assistant","tool_calls":[{"function":{"name":name,"arguments":{"order_id":"EV-101"}}}]}


class Agent(unittest.TestCase):
    def test_paths(self):
        for code,n in [("101",2),("102",1),("103",2),("999",0)]:
            self.assertEqual(len(p.run("EV-"+code)["trace"]),n)

    def test_mutation(self):
        self.assertFalse(p.run("Cancele EV-101")["trace"])

    def test_wrong_order(self):
        with self.assertRaises(ValueError):
            p.execute("check_payment",{"order_id":"EV-102"},"EV-101")

    def test_unavailable_tool(self):
        with self.assertRaises(ValueError):
            p.execute("refund",{"order_id":"EV-101"},"EV-101")

    def test_model_loop(self):
        with patch("ops_agent.agent.chat",side_effect=[call("check_payment"),call("check_delivery"),{}]) as mock:
            self.assertEqual(len(p.run("EV-101",True)["trace"]),2)
            self.assertEqual(mock.call_count,3)

    def test_repeat(self):
        with patch("ops_agent.agent.chat",return_value=call("check_payment")):
            self.assertIn("Revisão",p.run("EV-101",True)["answer"])
