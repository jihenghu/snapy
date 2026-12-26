// Column cost for RULE5 section 2: today's solve (snapy kernels), the net-flux solve A (same arithmetic as part 2's bench.cpp), A on closure inputs, and the closure's own work
// for one column (cell and face temperatures, WENO5 of temperature with snapy's own kernel, composition test, density change). One thread; random order inside each round.
#include <chrono>
#include <cstdio>
#include <vector>
#include <cstring>
#include <algorithm>
#include <random>
#include <string>
#include "src/implicit/vic_kernels.h"
#include "src/recon/recon_faces.hpp"
using namespace snap; using M=Eigen::Matrix<double,3,3>; using V=Eigen::Matrix<double,3,1>; using D=std::vector<double>;
const int nv=7; const double Ru=8.314462618,mw[3]={.002016,.004002602,.018015},cr[3]={2.5,1.5,3.}; double R[3],C[3],H[3];
struct Col { int n,m,P; double h,g,dz,kw; D w,L,F,ref,refA,wg,face,out,wp,du,du0,mass,area,vol,wl,wh,gp,k0,k1; std::vector<int> st,piv; std::vector<M> a,b,cc; std::vector<V> de,z0,z1; std::vector<char*> op; VicLayout Ly; int passes=0;
 void init(){ P=n+2; wp.assign(nv*P,0);du=wp;mass=wp;area.assign(P,1.);vol.assign(P,dz);wl.assign(P,.5);wh=wl;gp=wl;k0.assign(P,0.);k1=k0;st.assign(2*P,0);piv.assign(2*P,0);a.resize(P);b=a;cc=a;de.resize(P);z0=de;z1=de;out.assign(nv*n,0);kw=dz/12*g; Ly=VicLayout{n,2,P,1,false,false};
  for(int i=0;i<P;++i){int j=std::min(std::max(i-1,0),n-1); for(int k=0;k<nv;++k) wp[k*P+i]=w[k*n+j]; if(i==0||i==P-1) wp[1*P+i]*=-1; double y1=w[5*n+j],y2=w[6*n+j],r=(1-y1-y2)*R[0]+y1*R[1]+y2*R[2],q=(1-y1-y2)*C[0]+y1*C[1]+y2*C[2]; gp[i]=1+r/q;}
  for(int k=0;k<nv;++k) for(int i=0;i<n;++i) du[k*P+i+1]=L[k*n+i]; du0=du;
  op={(char*)(du.data()+1),(char*)(mass.data()+1),(char*)(wp.data()+1),(char*)(gp.data()+1),(char*)(area.data()+1),(char*)(vol.data()+1),(char*)(a.data()+1),(char*)(b.data()+1),(char*)(cc.data()+1),(char*)(de.data()+1),(char*)(wl.data()+1),(char*)(wh.data()+1),(char*)st.data(),(char*)piv.data(),(char*)(z0.data()+1),(char*)(z1.data()+1),(char*)k0.data(),(char*)k1.data()}; }
 void today(){ k0[0]=k1[0]=0.; std::memcpy(du.data(),du0.data(),du.size()*8); for(int i=0;i<n;++i) vic_assemble_cell<double,3>(op.data(),Ly,i,h,g,0); st[0]=0; vic_solve_column<double,3,2>(op.data(),Ly,h,0,false); vic_constituent_column<double,3>(du.data()+1,wp.data()+1,mass.data()+1,de.data()+1,vol.data()+1,n,0,2,P,1); }
 void net(){ std::memset(du.data(),0,du.size()*8);
  D rho(n),u(n),p(n),T(n),k(n),Z(n),hh(n),y(3*n),co(3*n),yf(3*(n-1)),Hf(n-1),A(n-1),A1(n-1),Fx(n-1),Cf(2*(n-1)); std::vector<int> dn(n-1); 
  {
   for(int i=0;i<n;++i){ rho[i]=w[i];u[i]=w[n+i];p[i]=w[4*n+i];y[n+i]=w[5*n+i];y[2*n+i]=w[6*n+i];y[i]=1-y[n+i]-y[2*n+i]; double rr=0,cv=0;for(int s=0;s<3;++s){rr+=y[s*n+i]*R[s];cv+=y[s*n+i]*C[s];} T[i]=p[i]/(rho[i]*rr);k[i]=rr/cv;Z[i]=std::sqrt((1+k[i])*p[i]*rho[i]);hh[i]=(rr+cv)*T[i]+.5*u[i]*u[i];for(int s=0;s<3;++s)co[s*n+i]=T[i]*(R[s]-k[i]*C[s]); }
   for(int q=0;q<n-1;++q){A[q]=F[q+1]+F[5*(n+1)+q+1]+F[6*(n+1)+q+1];dn[q]=A[q]<=0;} int it=0; 
   for(it=1;it<9;++it){ std::fill(a.begin(),a.end(),M::Identity()); for(auto&x:b)x.setZero(); for(auto&x:cc)x.setZero(); 
    // rhs without the faces
    for(int i=0;i<n;++i){ double lr=L[i]+L[5*n+i]+L[6*n+i]; double wr=0; int j=i; if(i==0) wr=kw*(-1.5*(L[0]+L[5*n]+L[6*n])+2*(L[1]+L[5*n+1]+L[6*n+1])-.5*(L[2]+L[5*n+2]+L[6*n+2])); else if(i==n-1) wr=kw*(1.5*lr-2*(L[i-1]+L[5*n+i-1]+L[6*n+i-1])+.5*(L[i-2]+L[5*n+i-2]+L[6*n+i-2])); else wr=kw*.5*((L[j+1]+L[5*n+j+1]+L[6*n+j+1])-(L[j-1]+L[5*n+j-1]+L[6*n+j-1]));
     V bb(lr,L[n+i],k[i]*(L[4*n+i]-wr)+co[i]*L[i]+co[n+i]*L[5*n+i]+co[2*n+i]*L[6*n+i]); de[i+1]=-bb;
     a[i+1](1,0)-=h*g; a[i+1](2,1)+=k[i]*u[i]; a[i+1](2,0)-=.5*k[i]*u[i]*u[i];
     double q=k[i]*kw; if(i==0){a[1](2,0)+=1.5*q;cc[1](2,0)-=2*q;} else if(i==n-1){a[n](2,0)-=1.5*q;b[n](2,0)+=2*q;} else {cc[i+1](2,0)-=.5*q;b[i+1](2,0)+=.5*q;} }
    k0[0]=-.5*k[0]*kw; k1[0]=.5*k[n-1]*kw;      // third point: K(2,0) = -k W, W(0,2)=-1/2 kw, W(n-1,n-3)=+1/2 kw
    for(int q=0;q<n-1;++q){ int d=dn[q]?q+1:q, d0_=A[q]<=0?q+1:q; double S0=A[q]/(h*rho[d0_]); A1[q]=A[q]*rho[d]/rho[d0_]; bool same=d==d0_&&std::fabs(A[q])>1e-10*h*(Z[q]+Z[q+1]);
     for(int s=0;s<3;++s){int row=s?4+s:0; yf[s*(n-1)+q]=same?F[row*(n+1)+q+1]/A[q]:y[s*n+d];} Hf[q]=same?F[4*(n+1)+q+1]/A[q]:hh[d];
     double zs=1/(Z[q]+Z[q+1]),ZL=Z[q],ZR=Z[q+1],rd=rho[d],vd=u[d]; double sv[2]={ZL*zs,ZR*zs},sp[2]={zs,-zs},pv[2]={ZL*ZR*zs,-ZL*ZR*zs},pp[2]={ZR*zs,ZL*zs};
     double BB[2][3],MM[2][3]; for(int e=0;e<2;++e){int i=q+e; double isd=(i==d); double bv=h*rd*sv[e],bp=h*rd*sp[e],br=h*S0*isd; double mv=h*pv[e]+vd*bv+A1[q]*isd,mp=h*pp[e]+vd*bp,mr=vd*br; double ir=1/rho[i],vr=u[i]*ir;
      BB[e][0]=br-bv*vr;BB[e][1]=bv*ir;BB[e][2]=bp;MM[e][0]=mr-mv*vr;MM[e][1]=mv*ir;MM[e][2]=mp;}
     double GA=F[4*(n+1)+q+1];
     for(int e=0;e<2;++e){ int i=q+e; double sg=e?-1/dz:1/dz; double cf=0; for(int s=0;s<3;++s)cf+=co[s*n+i]*yf[s*(n-1)+q]; double gf=k[i]*(-sg*Hf[q]+.5*g)-sg*cf; double ca=0; for(int s=0;s<3;++s){int row=s?4+s:0; ca+=co[s*n+i]*F[row*(n+1)+q+1];}
      de[i+1](0)-=sg*(A[q]-A1[q]); de[i+1](2)-=k[i]*(sg*GA-.5*g*A[q])+sg*ca+gf*A1[q];
      for(int e2=0;e2<2;++e2){ M& B=e2==e?a[i+1]:(e2?cc[i+1]:b[i+1]); for(int s=0;s<3;++s){B(0,s)+=sg*BB[e2][s];B(1,s)+=sg*MM[e2][s];B(2,s)-=gf*BB[e2][s];} } }
     Fx[q]=0; }
    // walls: P = p -/+ Z v
    a[1](1,0)-=h*Z[0]/dz*u[0]/rho[0]; a[1](1,1)+=h*Z[0]/dz/rho[0]; a[1](1,2)-=h/dz; a[n](1,0)-=h*Z[n-1]/dz*u[n-1]/rho[n-1]; a[n](1,1)+=h*Z[n-1]/dz/rho[n-1]; a[n](1,2)+=h/dz;
    st[0]=0; vic_solve_column<double,3,2>(op.data(),Ly,1.,0,false);
    bool ch=false; for(int q=0;q<n-1;++q){ int d=dn[q]?q+1:q,d0_=A[q]<=0?q+1:q; double zs=1/(Z[q]+Z[q+1]); double dvl=(de[q+1](1)-u[q]*de[q+1](0))/rho[q],dvr=(de[q+2](1)-u[q+1]*de[q+2](0))/rho[q+1]; double S0=A[q]/(h*rho[d0_]);
      Fx[q]=A1[q]+h*rho[d]*(Z[q]*dvl+Z[q+1]*dvr+de[q+1](2)-de[q+2](2))*zs+h*S0*de[d+1](0); int nw=Fx[q]<=0; if(nw!=dn[q])ch=true; Cf[q]=nw;} if(!ch)break; for(int q=0;q<n-1;++q)dn[q]=Cf[q]; }
   passes=it; double pr[7]={0}; for(int i=0;i<n;++i){ for(int s=0;s<3;++s){int row=s?4+s:0; double fu=i<n-1?yf[s*(n-1)+i]*Fx[i]-F[row*(n+1)+i+1]:0; out[row*n+i]=L[row*n+i]-(fu-pr[s])/dz; pr[s]=fu;} double gu=i<n-1?Hf[i]*Fx[i]-F[4*(n+1)+i+1]:0,mu=i<n-1?Fx[i]-A[i]:0; out[n+i]=de[i+1](1); out[4*n+i]=L[4*n+i]-(gu-pr[3])/dz+.5*g*(mu+pr[4]); pr[3]=gu;pr[4]=mu;}
  // corrected potential-energy work of the final density change; part 2's bench.cpp leaves this term out of the energy row
  D&dd=Tc2; dd.resize(n); for(int i=0;i<n;++i) dd[i]=out[i]+out[5*n+i]+out[6*n+i]-L[i]-L[5*n+i]-L[6*n+i];
  for(int i=1;i<n-1;++i) out[4*n+i]+=kw*.5*(dd[i+1]-dd[i-1]); out[4*n]+=kw*(-1.5*dd[0]+2*dd[1]-.5*dd[2]); out[4*n+n-1]+=kw*(1.5*dd[n-1]-2*dd[n-2]+.5*dd[n-3]); }
 }
 D Tc2;
 // closure: faces 0..n between cells f+2 and f+3 of the column with 3 ghost cells; face[side][row][f]
 D Tc,rn; int changed=0;
 void closure(){ static const auto tab=[]{ std::array<std::array<double,48>,2> t{}; for(int s=0;s<2;++s) for(int i=0;i<48;++i) t[s][i]=kUniformWeno5(i,s==1); return t; }();
  Tc.resize(m); rn.resize(2*(n+1)); changed=0; for(int i=0;i<m;++i){ double y1=wg[5*m+i],y2=wg[6*m+i]; Tc[i]=wg[4*m+i]/(wg[i]*((1-y1-y2)*R[0]+y1*R[1]+y2*R[2])); }
  D &ph=tmp; ph.resize(5); auto rec=[&](int c,int plus){ double phi[5]; double vs=weno_scale<5>(Tc.data()+c-2,1,true,phi); return vs==0.?0.:weno5_weighted<double,false>(phi,vs,tab[plus].data()); };
  for(int f=0;f<=n;++f){ int c=f+3; bool act=false; for(int s=5;s<7;++s) for(int q=f;q<f+6;++q) act|=std::fabs(wg[s*m+q]-wg[s*m+c])>1e-14;
   double tr[2]={rec(c-1,1),rec(c,0)}; const double*fa=face.data(); int N1=n+1; double um=std::max(std::fabs(fa[(0*nv+1)*N1+f]),std::fabs(fa[(1*nv+1)*N1+f])); act=act&&um>0.;
   for(int s=0;s<2;++s){ auto q=[&](int row){return fa[(s*nv+row)*N1+f];}; double y1=q(5),y2=q(6),t=q(4)/(q(0)*((1-y1-y2)*R[0]+y1*R[1]+y2*R[2])); bool ok=act&&tr[s]>0&&t>0; rn[s*N1+f]=ok?q(0)*(t/tr[s]):q(0); changed+=ok; } } }
 D tmp; };
int main(int c,char**v){ for(int s=0;s<3;++s){R[s]=Ru/mw[s];C[s]=R[s]*cr[s];H[s]=R[s]+C[s];} std::string lab=v[1]; FILE*f=fopen(("out/bench_"+lab+".bin").c_str(),"rb"); int nn[2]; double hd[3]; if(!f||fread(nn,4,2,f)!=2||fread(hd,8,3,f)!=3) return 1; Col X[2];
 for(auto&x:X){ x.n=nn[0];x.m=nn[1];x.h=hd[0];x.g=hd[1];x.dz=hd[2]; int n=x.n; x.w.resize(nv*n);x.L=x.w;x.F.resize(nv*(n+1));x.ref=x.w;x.refA=x.w;x.wg.resize(nv*x.m);x.face.resize(2*nv*(n+1)); for(D*d:{&x.w,&x.L,&x.F,&x.ref,&x.refA,&x.wg,&x.face}) if(fread(d->data(),8,d->size(),f)!=d->size()) return 1; x.init(); }
 int rounds=atoi(v[2]),reps=40; std::mt19937 rng(7); FILE*o=fopen(("out/times_"+lab+".txt").c_str(),"w"); const char*nm[5]={"today","A","A_on","closure","today_on"};
 for(int r=-20;r<rounds;++r){ int od[5]={0,1,2,3,4}; std::shuffle(od,od+5,rng); for(int k:od){ auto t=std::chrono::steady_clock::now(); for(int q=0;q<reps;++q){ if(k==0)X[0].today(); else if(k==1)X[0].net(); else if(k==2)X[1].net(); else if(k==3)X[0].closure(); else X[1].today(); } double us=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count()/reps; if(r>=0) fprintf(o,"%d %s %.4f\n",r,nm[k],us); } }
 auto chk=[](Col&x){ double e=0; int n=x.n; for(int r:{0,1,4,5,6}){ double s=0; for(int i=0;i<n;++i) s=std::max(s,std::fabs(x.refA[r*n+i])); for(int i=0;i<n;++i) e=std::max(e,std::fabs(x.out[r*n+i]-x.refA[r*n+i])/s);} return e; };
 double ef=0; int N1=X[0].n+1; for(int s=0;s<2;++s) for(int q=0;q<N1;++q) ef=std::max(ef,std::fabs(X[0].rn[s*N1+q]/X[1].face[s*nv*N1+q]-1));
 printf("CHECK %s: passes A %d, A with closure %d; A against two.py %.1e / %.1e; closure faces against snapy %.1e (%d side values changed)\n",lab.c_str(),X[0].passes,X[1].passes,chk(X[0]),chk(X[1]),ef,X[0].changed); }
