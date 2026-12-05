# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2025-2026 Benjamin Abendroth <braph93@gmx.de>

'''Example definition file.'''

import os
import sys
from .utils import print_err


_EXAMPLE = r'''
# This file defines completions for an `example` program with subcommands.
#
# The `example start` subcommand works like sudo, it takes a command with
# arguments.
#
# Options:
#
#   -h|--help:
#     If this option is specified, no more options will be suggested.
#
#   -v|--verbose:
#     This option may be specified multiple times.
#
#   --deprecated-option:
#     This option will not be shown in the option suggestions.
#
#   --preserve-env:
#     This option takes a comma-separated list of environment variables.
#
#   --foreground | --background:
#     These options are mutually exclusive.
#
#   --pid-file:
#     This option will only be suggested if --background is given.
#
#   --priority:
#     The values of this option won't be sorted alphabetically (see `nosort`).
#
#   -o|--options:
#     This option takes a comma-separated list of key=value pairs.
#
#   --pager:
#     This option takes an *optional* argument.
#
# Examples:
#
#   $ example start -vvv firefox http://example.com
#   $ example start --background --pid-file foo.pid firefox
#   $ example launch -o user=benny,group=benny firefox
#   $ example view-log --pager
#   $ example view-log --pager=less
#
# Note: For reasons of clarity, the `help:` parameter has been omitted.

# Defines can be handy if completers are reused or to keep the definition clean

prog: '%defines%'

complete_priority: ['choices', {
  'low':      'Run with lowest priority, background tasks only',
  'normal':   'Standard scheduling priority for regular tasks',
  'high':     'Higher priority for time-sensitive operations',
  'realtime': 'Real-time scheduling, may affect system responsiveness'
}]

complete_options: ['key_value_list', ',', '=', [
  ['lang',   'set language',  ['language']],
  ['user',   'set user',      ['user']],
  ['group',  'set group',     ['group']],
]]

---

prog: 'example'
options:
  - option_strings: ['-h', '--help']
    final: true # don't allow further options after this option

---

prog: 'example start'
aliases: ['launch'] # Also allow 'example launch'
options:
  - option_strings: ['-v', '--verbose']
    repeatable: true # This option can appear more than once

  - option_strings: ['--deprecated-option']
    hidden: true # Since deprecated, make this option hidden

  - option_strings: ['--preserve-env']
    complete: ['list', ['environment']] # Comma-separated list of env vars

  - option_strings: ['--priority']
    complete: 'complete_priority' # see %defines%
    nosort: true # Do not sort choices alphabetically; keep order

  # --foreground and --background are mutually exclusive
  - option_strings: ['--foreground']
    groups: ['start_mode']

  - option_strings: ['--background']
    groups: ['start_mode']

  - option_strings: ['--pid-file']
    complete: ['file']
    when: 'has_option --background' # Only show this option if --background

  # Comma-separated list of key=value Options, like `mount -o`
  - option_strings: ['-o', '--options']
    complete: 'complete_options' # see %defines%

positionals:
  - number: 1
    metavar: 'command'
    complete: ['command']

  - number: 2
    metavar: 'argument'
    repeatable: true
    complete: ['command_arg']

---

prog: 'example view-log'
options:
  - option_strings: ['--pager']
    metavar: 'command'
    complete: ['command']
    optional_arg: true # Allow --pager without argument
'''


def print_example():
    '''Print an example definition file.'''

    example = _EXAMPLE.strip()

    if os.isatty(sys.stdout.fileno()):
        print(example)
        print_err()
        print_err()
        print_err('To create an example definition file, use:')
        print_err('  $ crazy-complete --example > example.yaml')
        print_err()
    else:
        try:
            file = os.readlink(f"/proc/self/fd/{sys.stdout.fileno()}")
        except:
            file = 'FILE'

        print(example)
        print_err()
        print_err('To create completion scripts and try them out, use:')
        print_err()
        print_err(f'  Bash:')
        print_err(f'      $ crazy-complete bash {file} -o example.bash')
        print_err(f'      $ source example.bash')
        print_err(f'')
        print_err(f'  Fish:')
        print_err(f'      $ crazy-complete fish {file} -o example.fish')
        print_err(f'      $ source example.fish')
        print_err(f'')
        print_err(f'  Zsh:')
        print_err(f'      $ crazy-complete zsh --zsh-compdef=False {file} -o example.zsh')
        print_err(f'      $ source example.zsh')
        print_err()
