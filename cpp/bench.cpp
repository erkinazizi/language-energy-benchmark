// Energy benchmark kernels, C++17. Usage: bench <workload> <size>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <vector>
#include <unordered_map>
using namespace std;
static const long long M = 2147483647LL;           // Lehmer generator (MINSTD)
static inline long long nxt(long long s){ return s*48271LL % M; }

static void nbody(int steps){
  const double PI=3.141592653589793, SM=4*PI*PI, DP=365.24;
  double x[5]={0,4.84143144246472090e+00,8.34336671824457987e+00,1.28943695621391310e+01,1.53796971148509165e+01};
  double y[5]={0,-1.16032004402742839e+00,4.12479856412430479e+00,-1.51111514016986312e+01,-2.59193146099879641e+01};
  double z[5]={0,-1.03622044471123109e-01,-4.03523417114321381e-01,-2.23307578892655734e-01,1.79258772950371181e-01};
  double vx[5]={0,1.66007664274403694e-03*DP,-2.76742510726411e-03*DP,2.96460137564761618e-03*DP,2.68067772490389322e-03*DP};
  double vy[5]={0,7.69901118419740425e-03*DP,4.99852801234917238e-03*DP,2.37847173959480950e-03*DP,1.62824170038242295e-03*DP};
  double vz[5]={0,-6.90460016972063023e-05*DP,2.30417297573763929e-05*DP,-2.96589568540237556e-05*DP,-9.51592254519715870e-05*DP};
  double m[5]={SM,9.54791938424326609e-04*SM,2.85885980666130812e-04*SM,4.36624404335156298e-05*SM,5.15138902046611451e-05*SM};
  double px=0,py=0,pz=0;
  for(int i=0;i<5;i++){px+=vx[i]*m[i];py+=vy[i]*m[i];pz+=vz[i]*m[i];}
  vx[0]=-px/SM;vy[0]=-py/SM;vz[0]=-pz/SM;
  const double dt=0.01;
  for(int s=0;s<steps;s++){
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++){
      double dx=x[i]-x[j],dy=y[i]-y[j],dz=z[i]-z[j];
      double d2=dx*dx+dy*dy+dz*dz; double mag=dt/(d2*sqrt(d2));
      double mj=m[j]*mag, mi=m[i]*mag;
      vx[i]-=dx*mj;vy[i]-=dy*mj;vz[i]-=dz*mj;
      vx[j]+=dx*mi;vy[j]+=dy*mi;vz[j]+=dz*mi;
    }
    for(int i=0;i<5;i++){x[i]+=dt*vx[i];y[i]+=dt*vy[i];z[i]+=dt*vz[i];}
  }
  double e=0;
  for(int i=0;i<5;i++){
    e+=0.5*m[i]*(vx[i]*vx[i]+vy[i]*vy[i]+vz[i]*vz[i]);
    for(int j=i+1;j<5;j++){double dx=x[i]-x[j],dy=y[i]-y[j],dz=z[i]-z[j];e-=m[i]*m[j]/sqrt(dx*dx+dy*dy+dz*dz);}
  }
  printf("%.9f\n",e);
}
static void matmul(int n){
  vector<vector<double>> a(n,vector<double>(n)),b(n,vector<double>(n)),c(n,vector<double>(n));
  long long s=42;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){s=nxt(s);a[i][j]=(double)(s%100);s=nxt(s);b[i][j]=(double)(s%100);}
  for(int i=0;i<n;i++){ vector<double>&ci=c[i]; vector<double>&ai=a[i];
    for(int k=0;k<n;k++){ double v=ai[k]; vector<double>&bk=b[k];
      for(int j=0;j<n;j++) ci[j]+=v*bk[j]; } }
  double t=0; for(int i=0;i<n;i++)for(int j=0;j<n;j++)t+=c[i][j];
  printf("%lld\n",(long long)t);
}
static void sieve(int n){
  vector<unsigned char> f(n+1,0); long long cnt=0,sum=0;
  for(int i=2;(long long)i*i<=n;i++) if(!f[i]) for(int j=i*i;j<=n;j+=i) f[j]=1;
  for(int i=2;i<=n;i++) if(!f[i]){cnt++;sum+=i;}
  printf("%lld %lld\n",cnt,sum);
}
static void quicksort(int n){
  vector<long long> a(n); long long s=42; for(int i=0;i<n;i++){s=nxt(s);a[i]=s;}
  vector<int> st; st.push_back(0); st.push_back(n-1);
  while(!st.empty()){
    int hi=st.back();st.pop_back();int lo=st.back();st.pop_back();
    if(lo>=hi)continue;
    long long p=a[(lo+hi)/2]; int i=lo,j=hi;
    while(i<=j){ while(a[i]<p)i++; while(a[j]>p)j--; if(i<=j){long long t=a[i];a[i]=a[j];a[j]=t;i++;j--;} }
    st.push_back(lo);st.push_back(j);st.push_back(i);st.push_back(hi);
  }
  long long h=0; for(int i=0;i<n;i++) h=(h*31+a[i])%M;
  printf("%lld\n",h);
}
static void hashmap(int n){
  unordered_map<int,int> m; long long s=42; int keys=n/10;
  for(int i=0;i<n;i++){s=nxt(s);m[(int)(s%keys)]++;}
  long long h=0; for(auto&kv:m) h=(h+(long long)kv.first*kv.second)%M;
  printf("%zu %lld\n",m.size(),h);
}
int main(int c,char**v){
  const char*w=v[1]; int n=atoi(v[2]);
  if(!strcmp(w,"nbody"))nbody(n); else if(!strcmp(w,"matmul"))matmul(n); else if(!strcmp(w,"sieve"))sieve(n);
  else if(!strcmp(w,"quicksort"))quicksort(n); else if(!strcmp(w,"hashmap"))hashmap(n); else puts("ok");
  return 0;
}
