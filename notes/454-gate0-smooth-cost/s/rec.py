"""Apply the PRIVATE recording buffers to a tree (same text at both commits): x1 face states given to the Riemann solver,
explicit increment (with the species energy offsets as handed to the column solve) and explicit x1 transfers. Reads only; changes no result."""
import sys
p=sys.argv[1]+'/src/hydro/hydro_forward.cpp'; t=open(p).read()
R='''{  // PRIVATE DIAGNOSTIC
      auto keep_ = [&](char const* n, torch::Tensor const& t) {
        auto p = named_buffers(false).find(n);
        if (p == nullptr) register_buffer(n, t.clone());
        else p->copy_(t);
      };
      %s
    }
'''
a='    if (eg) eg->restore(wlr1, 0);\n\n    // Compute hydrostatic pressure correction\n'; assert t.count(a)==1
t=t.replace(a,'    '+R%'keep_("rec_face", wlr1);'+a)
b='  //// ------------ (7) Perform implicit correction ------------ ////\n'; assert t.count(b)==1
t=t.replace(b,'  '+R%'''auto d_ = du.clone();
      if (gravity_energy_correction.defined())
        d_[IPR].slice(-1, pmb->pcoord->il(), pmb->pcoord->iu() + 1) += gravity_energy_correction;
      d_[IPR].sub_(peos->internal_energy_offset(d_));
      keep_("rec_du", d_);
      keep_("rec_f1", freg.total(1));'''+b)
open(p,'w').write(t)
