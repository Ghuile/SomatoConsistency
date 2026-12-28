"""Check Equation 2 on a fixed, synthetic example. No fitting or study data."""
import torch
from model import check, original_micro_loss, packed_loss


def fixture():
    # Compatible [1,3] and [0,4] have variances 1 and 4. One excluded
    # original, one singleton and one incompatible-only example remain supervised.
    for device in ("cpu",):
        for w in [0.,1.]:
            p = torch.tensor([9.,1.,3.,0.,4.,-1.,2.], device=device, requires_grad=True)
            y = torch.zeros(4,device=device)
            q = torch.tensor([0,1,1,1,1,1,0],device=device,dtype=torch.bool)
            m = torch.tensor([0,0,0,1,1,2,3],device=device)
            ref = original_micro_loss(p,y,m,q,w,4,2)[0]
            manual = ((8.5+.5+2.5)/3+3.5/2+.5+1.5)/4 + w*2.5
            check(abs(ref.item()-manual)<1e-6, "Equation 2")
            z = (packed_loss(p[:3],y[:1],[(3,1)],w,4,2)
                 + packed_loss(p[3:],y[1:],[(2,0),(1,0),(1,1)],w,4,2))
            torch.testing.assert_close(ref,z)
            torch.testing.assert_close(torch.autograd.grad(ref,p)[0],torch.autograd.grad(z,p)[0])
            empty = packed_loss(p[5:],y[2:],[(1,0),(1,1)],w,2,0)
            check(empty.item()==1 and original_micro_loss(p[5:],y[2:],m[5:]-2,q[5:],w,2,0)[0].item()==1, "Empty eligibility")
    check((torch.tensor([0.,1.],dtype=torch.float16).float()*8+32).tolist()==[32,40], "Inverse units")


if __name__ == "__main__":
    fixture()
    print("Loss values and gradients agree on the CPU fixture.")
