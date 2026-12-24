// One small supervisor per command: adopts everything the command leaves behind, ends it, and exits only when nothing is left.
#define _GNU_SOURCE
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
static void end_children(void) { char p[64]; int c; snprintf(p, sizeof p, "/proc/self/task/%d/children", getpid()); FILE *f = fopen(p, "r"); if (!f) return; while (fscanf(f, "%d", &c) == 1) kill(c, SIGKILL); fclose(f); }
int main(int n, char **a) {
  if (prctl(PR_SET_CHILD_SUBREAPER, 1)) return 125;
  int uid = getenv("CMD_UID") ? atoi(getenv("CMD_UID")) : 0; pid_t m = fork();
  if (!m) { if (uid && (setgid(uid) || setuid(uid))) _exit(125); prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0); execv("/bin/sh", (char *[]){"sh", "-c", a[1], 0}); _exit(125); }
  int s, st = 0; pid_t p; while ((p = waitpid(-1, &s, 0)) != m) ; st = s;
  for (;;) { end_children(); while ((p = waitpid(-1, 0, WNOHANG)) > 0) ; if (p < 0 && errno == ECHILD) break; nanosleep(&(struct timespec){0, 2000000}, 0); }
  return WIFEXITED(st) ? WEXITSTATUS(st) : 128 + WTERMSIG(st);
}
