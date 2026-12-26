# GNU C Library in the history of this repository

**Older commits of this repository contain a small program, `report`, with parts of the GNU C Library (glibc).** It is a helper of one experiment, a statically linked program for Linux on arm64, and stands in `architect-review.tar.gz` one folder above. The library and its use are covered by the GNU Lesser General Public License, version 2.1 or later. Copyright 1991-2025 Free Software Foundation, Inc.

**The current version doesn't contain it any more,** and the service never used it. It was removed on 26 December 2026, because the experiment builds it itself. Everything else in the archive is unchanged, also the results.

| | |
|---|---|
| Text of the license | [`LGPL-2.1.txt`](LGPL-2.1.txt) |
| Notices of all authors | [`debian-copyright.txt`](debian-copyright.txt) |
| Commits with the program | From `420ad4e` until it was removed |
| Commits with the complete source, license and notices next to it | From `399b975` until it was removed |

## To get the program, its source and the source of the library

In a clone of this repository:

```sh
p=docs/evidence/q08-crash-loop/measured/results/memory
git archive -o materials.tar 399b975585cff28237fbb6d87da9f9cc7e281452 "$p/glibc-source" "$p/architect-review.tar.gz"
```

In a clone without the history, run `git fetch --depth 1 origin 399b975585cff28237fbb6d87da9f9cc7e281452` first. `materials.tar` then contains:

| File | SHA-256 |
|---|---|
| `glibc_2.41.orig.tar.xz`, `glibc_2.41-12+deb13u6.debian.tar.xz`: the complete source of the library, Debian package `glibc` 2.41-12+deb13u6, unchanged | In the `.dsc` file next to them, whose signature was not checked |
| `report`, in `architect-review.tar.gz` | `0e064591fda75f8e77e231e0588bc399bc867d427cf0a77f087764a04dde8e04` |
| `report.c`, in `architect-review.tar.gz`, also in the current version | `666ab0374d4f6bf6f300d4e837160a70d45e319a66ad8f69a1306b79e2b0eae9` |

Tested by `architect` on 26 December 2026 in a complete clone and in one without history: both checksums were right, and both source archives matched the `.dsc` file.

## To build it again

```sh
docker run --rm --platform linux/arm64 -v "$PWD:/code" -w /code gcc@sha256:e2338072078aed0635b9e06de17d9fe2692adbd6d86515523e9f7cb635dc2e34 gcc -static -O2 -Wall -Wextra -o report report.c
```

This gave the same file again, byte for byte. The image is `gcc:latest` of 25 December 2026 and contains `libc6-dev` 2.41-12+deb13u6. The script of the experiment, `common.py`, uses `gcc:latest`, so a later image can give another file.

**With a changed library:** build the library from the source above and link `report.c` against it with the same command. You may change `report` for your own use, and take it apart to find faults in such changes.

The program also contains parts of libgcc, under GPL version 3 with the GCC Runtime Library Exception, which allows this use without further conditions for a program compiled by GCC.

## What stays open

**The commits from `420ad4e` until just before `399b975` contain the program without this notice, the license and the source.** Whoever downloads only one of these versions gets it without them. The history stays as it is, by decision of the lead engineer. The source is available in the same repository, which section 6 of the license accepts as far as the team can judge it. That is no legal advice. Whoever passes on such a version or the archive has to add the notice and the license.

It was the only compiled program in the repository and its history. Searched on 26 December 2026, also inside all archives.
