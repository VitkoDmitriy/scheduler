# hold-output.pl USER [KILL]
# Copies both output streams of the shell of this user and keeps them open. The clean-up of the service
# cannot reach this process, because it belongs to another user and another container.
# With KILL, the service is killed 30 ms after the end of the shell, while it waits for the output.
use strict;
my ($user, $kill) = @ARGV;
my ($shell, $service);
for my $path (glob '/proc/[0-9]*') {
  open my $file, '<', "$path/status" or next;
  my $status = join '', <$file>;
  my ($id) = $path =~ /(\d+)/;
  $shell //= $id if $status =~ /^Uid:\s+$user\b/m && $status =~ /^Name:\s+(sh|dash)$/m;
  $service = $id if $status =~ /^Uid:\s+0\b/m && $status =~ /^Name:\s+(node|MainThread)$/m;
}
die "no shell of user $user" unless $shell;
# pidfd_open and pidfd_getfd have the same numbers on x86-64 and arm64.
my $process = syscall 434, $shell + 0, 0;
die "pidfd_open: $!" if $process < 0;
for my $stream (1, 2) {
  die "pidfd_getfd: $!" if syscall(438, $process, $stream, 0) < 0;
}
$| = 1;
print "holding\n";
my $ends = '';
vec($ends, $process, 1) = 1;
select $ends, undef, undef, 30;
if ($kill) {
  select undef, undef, undef, 0.03;
  kill 'KILL', $service or die "cannot kill the service $service: $!";
}
sleep 5;
