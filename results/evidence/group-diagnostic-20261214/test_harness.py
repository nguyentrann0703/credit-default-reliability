import unittest
import numpy as np
import pandas as pd
import runner
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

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

    def test_manifest_only_scientific_outputs(self):
        names=runner.scientific_artifact_names()
        self.assertIn('predictions-private.csv',names)
        self.assertEqual(len([n for n in names if n.startswith('preprocess-')]),30)
        self.assertFalse(any(n.startswith('.') or n.endswith(('.py','.log','.jsonl')) for n in names))

class SavedArtifactRegression(unittest.TestCase):
    """Copy existing measurements; never run runner.main or estimator methods."""
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.out=root/'fresh-output'
        self.out.mkdir()
        fixture=Path(os.environ['DIAGNOSTIC_FIXTURE'])
        self.original=fixture/'historical-8de85b2/runner.py'
        for name in runner.scientific_artifact_names()+['fit-log.jsonl','artifact-hashes.json']:
            shutil.copy2(fixture/name,self.out/name)
        scripts=root/'scripts'; scripts.mkdir()
        shutil.copy2(Path(runner.__file__).with_name('verifier.py'),scripts/'verifier.py')
        shutil.copy2(self.original,scripts/'runner.py')
        spec=importlib.util.spec_from_file_location('fresh_verifier',scripts/'verifier.py')
        self.v=importlib.util.module_from_spec(spec); spec.loader.exec_module(self.v)

    def verify(self,explicit=True):
        argv=['verifier.py','--repo',os.environ['DIAGNOSTIC_REPO'],'--raw',os.environ['DIAGNOSTIC_RAW'],'--out',str(self.out)]
        if explicit: argv+=['--runner',str(self.original)]
        def prohibit(frame,event,arg):
            if event=='call' and frame.f_code.co_name in {'fit','fit_transform','predict','predict_proba','partial_fit'}:
                raise AssertionError('No-fit guard: estimator/preprocessor method forbidden')
        previous=sys.getprofile()
        try:
            sys.setprofile(prohibit)
            with patch.object(sys,'argv',argv),contextlib.redirect_stdout(io.StringIO()): self.v.main()
        finally: sys.setprofile(previous)

    def test_fresh_output_explicit_original_runner_elsewhere(self):
        self.assertFalse((self.out/'runner.py').exists())
        Path(self.v.__file__).with_name('runner.py').unlink()
        self.verify()
        result=json.loads((self.out/'verification.json').read_text())
        self.assertEqual(result['executed_runner_sha256'],hashlib.sha256(self.original.read_bytes()).hexdigest())

    def test_default_falls_back_to_sibling_runner(self):
        self.verify(explicit=False)

    def test_hidden_os_entry_mutation_and_deletion_ignored(self):
        manifest=json.loads((self.out/'artifact-hashes.json').read_text())
        manifest['.DS_Store']='obsolete OS hash'
        (self.out/'artifact-hashes.json').write_text(json.dumps(manifest))
        hidden=self.out/'.DS_Store'
        hidden.write_bytes(b'mutated Finder metadata')
        self.verify()
        hidden.unlink()
        self.verify()

    def test_scientific_hash_corruption_rejected(self):
        with (self.out/'predictions-private.csv').open('a') as f: f.write('\n')
        with self.assertRaisesRegex(AssertionError,'artifact hash predictions-private.csv'): self.verify()

    def test_runner_mismatch_rejected_unless_correct_explicit_runner(self):
        shutil.copy2(runner.__file__,self.out/'runner.py')
        with self.assertRaisesRegex(AssertionError,'executed runner hash'): self.verify(explicit=False)
        self.verify()

if __name__=='__main__': unittest.main()
