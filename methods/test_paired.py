"""Small deterministic tests. No cohort files are opened."""
import unittest

import numpy as np

from paired import Design,exclusion_scores
import sc_reanalysis01_metrics as metrics


class PairedTests(unittest.TestCase):
    def test_paired_seed_draws(self):
        a = np.arange(20,dtype=float).reshape(5,4)
        b = a + np.array([5,1,-3,2])[None,:] * np.array([5,-3,7,4,11])[:,None]
        d = Design(list("ABCD"),[10,11,12,13,14],17,137,metrics)
        levels,values = d.compare(a,b)
        expected = [np.mean([(b-a)[k,i] for k in seeds for i in ids])
                    for ids,seeds in zip(d.ix,d.jx)]
        np.testing.assert_allclose(values,expected)
        self.assertAlmostEqual(levels["delta"],np.mean(b-a))
        np.testing.assert_allclose(d.compare(b,a)[1],-values)
        with self.assertRaises(ValueError):
            d.compare(a,b[:,:-1])

    def test_fixed_ensemble(self):
        fits = np.array([[1.,-2.],[-1.,2.]])
        losses = np.abs(fits.mean(axis=0,keepdims=True))
        self.assertNotEqual(losses.mean(),np.abs(fits).mean())
        d = Design(["01","02"],[],17,101,metrics)
        self.assertIsNone(d.jx)
        self.assertEqual(d.compare(losses,losses)[0]["high"],0)

    def test_unavailable_slots_and_equal_weight(self):
        original = np.ones((3,4,2,3))
        original[1] *= -2
        shift = np.full(original.shape,np.nan)
        shift[...,0] = 2
        shift[:,1,:,1] = 10
        z = exclusion_scores(original,shift,np.zeros(3))
        np.testing.assert_array_equal(z["available"],[1,1,0])
        np.testing.assert_array_equal(z["complete"],[1,0,0])
        self.assertEqual(z["available_shift"].mean(),6)
        self.assertNotEqual(np.nanmean(shift),6)
        self.assertEqual(z["complete_shift"].mean(),2)
        self.assertEqual(z["mae"].shape,(3,2,3))
        self.assertEqual(z["fixed"].mean(),0)
        self.assertAlmostEqual(z["mae"].mean(),4/3)

    def test_bad_mask_and_signed_shifts(self):
        original = np.ones((3,4,2,4))
        for value in (np.nan,np.inf,-1.):
            shift = original.copy()
            shift[0,0,1,2] = value
            with self.assertRaises(ValueError):
                exclusion_scores(original,shift,np.zeros(4))

    def test_ids_must_be_distinct(self):
        with self.assertRaises(ValueError):
            Design(["01","01"],[1,2],17,10,metrics)


if __name__=="__main__":
    unittest.main()
