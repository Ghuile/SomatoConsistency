"""Paired inference for equal-person, already reduced scores. No file output."""
import hashlib

import numpy as np


def digest(a):
    return hashlib.sha256(a.astype("<i8",copy=False).tobytes()).hexdigest()


class Design:
    """One set of indices per ordered person roster and paired seed set.

    Supply the companion's sc_reanalysis01_metrics module. For a fixed
    predictor use no seed IDs and supply scores with a singleton seed axis.
    """
    def __init__(self, ids, seed_ids, seed, draws, metrics):
        n, s = len(ids), len(seed_ids)
        if n == 0 or len(set(ids)) != n or len(set(seed_ids)) != s:
            raise ValueError("Nonempty, unique identifiers required")
        self.metrics = metrics
        self.shape = (max(s,1),n)
        if s:
            ix,jx,initial,final = metrics.bootstrap_draws(n,s,dict(seed=seed, draws=draws))
        else:
            rng = np.random.Generator(np.random.PCG64(seed))
            initial = rng.bit_generator.state
            ix = rng.integers(n,size=(draws,n))
            final = rng.bit_generator.state
            jx = None
        self.ix, self.jx = ix,jx
        self.record = dict(seed=seed,draws=draws,participant_order=list(ids),seed_order=list(seed_ids),
                           before=initial,after=final,people_sha256=digest(ix),
                           seed_sha256=None if jx is None else digest(jx))
        self.people_counts = self._counts(ix,n)
        self.fit_counts = self._counts(jx,s) if s else np.ones((draws,1))

    @staticmethod
    def _counts(ix,n):
        offsets = np.arange(len(ix))[:,None]*n
        return np.bincount((ix+offsets).ravel(),minlength=len(ix)*n).reshape(len(ix),n)

    def compare(self, reference, treatment):
        x, y = np.asarray(reference,float), np.asarray(treatment,float)
        if x.shape != self.shape or y.shape != self.shape or not np.isfinite([x,y]).all():
            raise ValueError("Require complete, matched seed by participant scores")
        diff = y-x
        if self.jx is None:
            values = diff[0,self.ix].mean(1)
        else:
            _,values = self.metrics.paired_means(diff,self.ix,self.jx)
        # Independent reconstruction via sampling multiplicities.
        repeated = (self.people_counts @ diff.T * self.fit_counts).sum(1)/diff.size
        np.testing.assert_allclose(values,repeated,rtol=0,atol=1e-11)
        low,high = np.quantile(values,[.025,.975],method="linear")
        return dict(reference=x.mean(),treatment=y.mean(),delta=diff.mean(),
                    low=low,high=high),values


def exclusion_scores(original, shift, y):
    """Input axes: seed, omitted operation, method, person. Shift is the absolute diagonal."""
    if original.shape!=shift.shape or original.ndim!=4 or original.shape[2:]!=(2,len(y)):
        raise ValueError("Unexpected omission grid")
    mask = np.isfinite(shift)
    if (not np.isfinite(original).all() or not np.isfinite(y).all() or np.isinf(shift).any()
            or (shift[mask]<0).any() or not np.all(mask==mask[0,:,0,:][None,:,None,:])):
        raise ValueError("Incomplete original, inconsistent missingness or signed shift")
    has = mask[0,:,0,:]
    available = has.any(0)
    complete = has.all(0)
    mae = np.abs(original-y).mean(1)
    fixed = np.abs(original.mean(0)-y).mean(0,keepdims=True)
    return dict(complete=complete,available=available,mae=mae,fixed=fixed,
                complete_shift=shift[...,complete].mean(1),
                available_shift=np.nanmean(shift[...,available],axis=1))
