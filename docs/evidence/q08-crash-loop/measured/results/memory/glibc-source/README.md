# License and source of the GNU C Library in `report`

**The program `report` in [`architect-review.tar.gz`](../architect-review.tar.gz) contains parts of the GNU C Library (glibc).** It is a helper of one experiment, a statically linked program for Linux on arm64. It is no part of the service. Only the archived experiment itself starts it. The library and its use are covered by the GNU Lesser General Public License, version 2.1 or later. Copyright 1991-2025 Free Software Foundation, Inc.

| What the license asks for | Where |
|---|---|
| The text of the license | [`LGPL-2.1.txt`](LGPL-2.1.txt) |
| The notices of all authors | [`debian-copyright.txt`](debian-copyright.txt) |
| The complete source of the library, Debian package `glibc` 2.41-12+deb13u6, unchanged | `glibc_2.41.orig.tar.xz`, `glibc_2.41-12+deb13u6.debian.tar.xz`, `glibc_2.41-12+deb13u6.dsc` |
| The source of the program that uses it | `report.c` in `architect-review.tar.gz` |

**To link it again with a changed library:** build the library from the source above, and then `gcc -static -O2 -Wall -Wextra -o report report.c` against it. You may change `report` for your own use, and take it apart to find faults in such changes.

**How the version was found:** the program was built with the image `gcc:latest` of 25 December 2026 (`gcc@sha256:e2338072078aed0635b9e06de17d9fe2692adbd6d86515523e9f7cb635dc2e34`). It contains `libc6-dev` 2.41-12+deb13u6. The same command in this image gives the same file again, byte for byte (SHA-256 `0e064591fda75f8e77e231e0588bc399bc867d427cf0a77f087764a04dde8e04`). The source comes from `deb.debian.org`, and its checksums are those in the `.dsc` file. Its signature was not checked.

The program also contains parts of libgcc, under GPL version 3 with the GCC Runtime Library Exception, which allows this use without further conditions for a program compiled by GCC.

It is the only compiled program in the repository and its history. Searched on 26 December 2026, also inside all archives.
