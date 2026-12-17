/* Runs one command and prints: wall_s user_s sys_s maxrss_bytes energy_J(-1 if unavailable)
   On macOS, energy is the kernel's per-process CPU energy counter (ri_energy_nj),
   read after the child exits and before it is reaped. */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <sys/wait.h>
#include <sys/resource.h>
#ifdef __APPLE__
#include <libproc.h>
#endif
int main(int c,char**v){
  struct timespec a,b; siginfo_t si; struct rusage r; int st; double e=-1;
  clock_gettime(CLOCK_MONOTONIC,&a);
  pid_t p=fork();
  if(p==0){ int d=open(v[1],O_WRONLY|O_CREAT|O_TRUNC,0644); dup2(d,1); execvp(v[2],v+2); _exit(127); }
  waitid(P_PID,p,&si,WEXITED|WNOWAIT);
  clock_gettime(CLOCK_MONOTONIC,&b);
#if defined(__APPLE__) && defined(RUSAGE_INFO_V6)
  struct rusage_info_v6 ri;
  if(proc_pid_rusage(p,RUSAGE_INFO_V6,(rusage_info_t*)&ri)==0 && ri.ri_energy_nj>0) e=ri.ri_energy_nj/1e9;
#endif
  wait4(p,&st,0,&r);
  double rss=r.ru_maxrss;
#ifndef __APPLE__
  rss*=1024;
#endif
  printf("%.6f %.6f %.6f %.0f %.9f\n",(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9,
   r.ru_utime.tv_sec+r.ru_utime.tv_usec/1e6, r.ru_stime.tv_sec+r.ru_stime.tv_usec/1e6, rss, e);
  return WIFEXITED(st)?WEXITSTATUS(st):1;
}
