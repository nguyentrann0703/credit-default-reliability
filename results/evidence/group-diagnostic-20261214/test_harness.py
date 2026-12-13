import unittest
import numpy as np
import pandas as pd
import runner

class Acceptance(unittest.TestCase):
    def test_group_key_excludes_identity_and_label_and_keeps_mixed(self):
        f = pd.DataFrame({'ID':[3,4,5], 'a':[2,2,1], 'b':[0,0,9], 'y':[0,1,0]})
        c,h = runner.groups(f,['a','b'])
        self.assertEqual(c.tolist(),[0,0,1])
        f['ID'] += 20
        f['y'] = 1-f.y
        d,j = runner.groups(f,['a','b'])
        np.testing.assert_array_equal(c,d)
        self.assertEqual(h,j)
        self.assertEqual(len(c),3)

    def test_probabilities_promote_float32_and_reject_invalid(self):
        p = runner.checked_probability(np.array([0,1,.5],dtype='float32'),3)
        self.assertEqual(p.dtype,np.dtype('float64'))
        for bad in ([np.nan,0],[np.inf,0],[-.1,1],[0,1.1]):
            with self.assertRaises(ValueError): runner.checked_probability(bad,2)
        with self.assertRaises(ValueError): runner.checked_probability([.5],2)

    def test_strict_parameter_encoding_preserves_nan_sentinel(self):
        self.assertEqual(runner.clean({'missing':np.nan,'x':None}),{'missing':'nan','x':None})

if __name__=='__main__': unittest.main()
