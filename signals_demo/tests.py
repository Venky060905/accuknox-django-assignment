import threading

# TransactionTestCase, not TestCase: TestCase wraps every test in a transaction,
# which would hide the difference between autocommit and atomic().
from django.test import TransactionTestCase

from . import experiments


class SignalBehaviourTests(TransactionTestCase):
    def test_q1_signals_are_synchronous(self):
        result = experiments.synchronous_experiment(delay=0.5)
        self.assertEqual(
            result["events"],
            [
                "caller: before save()",
                "receiver started",
                "receiver finished",
                "caller: after save()",
            ],
        )
        self.assertGreaterEqual(result["elapsed"], 0.45)

    def test_q2_receiver_runs_in_callers_thread(self):
        observations = experiments.thread_experiment()
        for seen in observations.values():
            self.assertEqual(seen["receiver_thread"], seen["caller_thread"])
            self.assertEqual(seen["local_seen_by_receiver"], "set by caller")
        self.assertEqual(observations["current thread"]["caller_thread"], threading.get_ident())
        self.assertNotEqual(observations["worker thread"]["caller_thread"], threading.get_ident())

    def test_q3_callers_rollback_undoes_receivers_write(self):
        seen = experiments.caller_rolls_back_experiment()
        self.assertTrue(seen["receiver_in_atomic_block"])
        self.assertTrue(seen["receiver_sees_order"])
        self.assertEqual(seen["inside_transaction"], {"orders": 1, "audit_logs": 1})
        self.assertEqual(seen["after_rollback"], {"orders": 0, "audit_logs": 0})

    def test_q3_receiver_failure_undoes_callers_write(self):
        self.assertEqual(experiments.receiver_fails_experiment(), {"orders": 0, "audit_logs": 0})

    def test_q3_caveat_autocommit_row_survives(self):
        self.assertEqual(experiments.autocommit_experiment(), {"orders": 1, "audit_logs": 0})
