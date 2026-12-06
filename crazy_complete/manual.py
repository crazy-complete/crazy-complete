# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2025-2026 Benjamin Abendroth <braph93@gmx.de>

'''Built-in manual.'''

from . import completers
from . import yaml_colorize
from .errors import CrazyError
from .str_utils import indent, join_with_wrap


class TerminalFormatter:
    '''Format string for terminals.'''

    def __init__(self, use_colors, tab_width):
        self.use_colors = use_colors
        self.tab_width = tab_width
        self.tab = ' ' * tab_width

    def bold(self, s):
        '''Make bold string.'''

        if not self.use_colors:
            return s

        return f"\033[1m{s}\033[0m"

    def underline(self, s):
        '''Make underline string.'''

        if not self.use_colors:
            return s

        return f"\033[4m{s}\033[0m"


def _make_command_section(name, formatter):
    r = formatter.bold('COMMAND')
    r += f'\n{formatter.tab}{name}'
    return r


def _make_description_section(module, formatter):
    r = formatter.bold('DESCRIPTION')
    r += f'\n{formatter.tab}{module.SHORT}'

    long = getattr(module, 'LONG', None)
    if long:
        r += '\n\n'
        r += indent(long.strip(), formatter.tab_width)

    return r


def _make_example_section(module, formatter):
    r = formatter.bold('EXAMPLE')
    r += '\n'

    definition = module.DEFINITION.strip()
    if formatter.use_colors:
        definition = yaml_colorize.colorize(definition)

    r += indent(definition, formatter.tab_width)
    return r


def _make_output_section(module, formatter):
    r = formatter.bold('OUTPUT')
    r += '\n'
    r += indent(module.OUTPUT.strip(), formatter.tab_width)
    return r


def _make_notes_section(notes, formatter):
    if not notes:
        return ''

    r = [formatter.bold('NOTES')]
    for note in notes:
        note = f'{formatter.tab}- {note}'
        r.append(note)

    return '\n'.join(r)


def _make_see_also_section(module, formatter):
    also = getattr(module, 'ALSO', None)
    if not also:
        return ''

    r = formatter.bold('SEE ALSO')
    r += '\n'

    for name, desc in also.items():
        r += f'{formatter.tab}{formatter.bold(name)}: {desc}\n'

    return r.rstrip()


def print_help_for_command(name, use_colors):
    '''Print a manual like help for command `name`.'''

    try:
        module = completers.load(name)
    except ModuleNotFoundError:
        raise CrazyError(f'Command not found: {name}')

    formatter = TerminalFormatter(use_colors, 4)

    notes = list(getattr(module, 'NOTES', None) or [])
    implemented = getattr(module, 'IMPLEMENTED', None)
    if implemented:
        r = 'This completer is currently only implemented in '
        r += implemented[0]
        if len(implemented) > 1:
            r += ' and '
            r += implemented[1]
        notes.append(r)

    r = [
        _make_command_section(name, formatter),
        _make_description_section(module, formatter),
        _make_example_section(module, formatter),
        _make_output_section(module, formatter),
        _make_notes_section(notes, formatter),
        _make_see_also_section(module, formatter),
    ]

    print()
    print('\n\n'.join(l for l in r if l))
    print()


def print_help_topic(topic, use_colors):
    '''Print help for `topic`.'''

    if topic in (None, '', 'all'):
        print()
        print(_make_topic_overview(use_colors))
        print()
        return

    try:
        print_help_for_command(topic, use_colors)
        return
    except CrazyError:
        pass

    if topic in TOPICS:
        print_help_for_topic(topic, use_colors)
        return

    print('Topic not found')
    print('')
    print(_make_topic_overview(use_colors))


# Contexts in which a key of a definition file can appear
COMMANDLINE = 'COMMANDLINE'
OPTIONS = 'OPTIONS'
POSITIONALS = 'POSITIONALS'
CONDITIONALS = 'CONDITIONALS'

# Each key of a definition file can appear in one or more contexts.
# TOPICS maps key -> {context: info}.
#
# Info fields:
#   description: str         Text of the description
#   synopsis:    str         A single line of YAML syntax
#   notes:       list[str]   Additional notes
#   example:     str         A YAML example
#   see_also:    list[tuple] Related topics (name, description)
TOPICS = {}


def _add_topic(topic, context, description, synopsis,
               notes=None, example=None, see_also=None):
    info = {
        'description': description,
        'synopsis': synopsis
    }

    if notes:
        info['notes'] = notes
    if example:
        info['example'] = example
    if see_also:
        info['see_also'] = see_also

    if topic not in TOPICS:
        TOPICS[topic] = {}
    TOPICS[topic][context] = info


_add_topic('prog', COMMANDLINE,
           'The name of the command or subcommand for which you want to\n'
           'create a completion. This key is required. Subcommands are\n'
           'defined by appending the subcommand name,\n'
           'e.g. prog: "example start"',
           'prog: "<PROGRAM NAME>"',
           example=r"""
prog: 'example'
""",
           see_also=[
               ('aliases', 'Alternative names for the program or for subcommands'),
           ])

_add_topic('option_strings', OPTIONS,
           'The option strings of the option. This key is required',
           'option_strings: ["<OPTION STRING>", ...]',
           example=r"""
prog: 'example'
options:
  - option_strings: ['-h', '--help']
""",
           see_also=[
               ('complete', 'Method used to complete the argument'),
           ])

_add_topic('number', POSITIONALS,
           'The order of the positional argument (e.g., 1 for the first argument).\n'
           'This key is required and must be a positive integer',
           'number: <NUMBER>',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    metavar: 'FILE'
""",
           see_also=[
               ('complete', 'Method used to complete the argument'),
           ])

_add_topic('metavar', OPTIONS,
           'The placeholder used for the argument (e.g., "FILE"). For options,\n'
           'requires complete to be set',
           'metavar: "<METAVAR>"',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--file']
    metavar: 'FILE'
    complete: ['file']
""")

_add_topic('metavar', POSITIONALS,
           'The placeholder used for the argument (e.g., "FILE"). For options,\n'
           'requires complete to be set',
           'metavar: "<METAVAR>"',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    metavar: 'FILE'
""")

_add_topic('aliases', COMMANDLINE,
           'Specify alternative program names for which this completion should also\n'
           'apply. For subcommands, the aliases must not include the program name',
           'aliases: ["<ALIAS>", ...]',
           example=r"""
prog: 'example start'
aliases: ['launch']
""",
           see_also=[
               ('prog', 'The name of the command or subcommand'),
           ])

_add_topic('help', COMMANDLINE,
           'A description of the command, subcommand, option,\n'
           'or positional argument',
           'help: "<PROGRAM DESCRIPTION>"',
           example=r"""
prog: 'example'
help: 'An example program'
""")

_add_topic('help', OPTIONS,
           'A description of the command, subcommand, option,\n'
           'or positional argument',
           'help: "<OPTION DESCRIPTION>"',
           example=r"""
prog: 'example'
options:
  - option_strings: ['-v', '--verbose']
    help: 'Increase output verbosity'
""")

_add_topic('help', POSITIONALS,
           'A description of the command, subcommand, option,\n'
           'or positional argument',
           'help: "<POSITIONAL DESCRIPTION>"',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    metavar: 'FILE'
    help: 'The file to process'
""")

_add_topic('optional_arg', OPTIONS,
           'Indicates if the argument of the option is optional. Defaults to false.\n'
           'Requires complete to be set',
           'optional_arg: <BOOL>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--log']
    optional_arg: true
    complete: ['file']
""",
           see_also=[
               ('complete', 'Method used to complete the argument'),
           ])

_add_topic('complete', OPTIONS,
           'Defines the method used to provide possible completions for the\n'
           'argument. If not set, an option does not take an argument; a positional\n'
           'argument defaults to ["none"]. Use ["none"] if an argument is expected\n'
           'but no specific completion method applies',
           'complete: <COMPLETE ACTION>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--user']
    complete: ['user']
""")

_add_topic('nosort', OPTIONS,
           'Do not sort completion suggestions alphabetically; keep them in the\n'
           'order generated by the completer. Defaults to false',
           'nosort: <BOOL>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--mode']
    complete: ['choices', ['zebra', 'cat', 'monkey']]
    nosort: true
""")

_add_topic('repeatable', OPTIONS,
           'Indicates whether an option or positional argument can be repeated.\n'
           'Defaults to false. A repeatable positional argument must be the last\n'
           'positional argument and cannot be used if the command has subcommands',
           'repeatable: <BOOL>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['-v', '--verbose']
    repeatable: true
""")

_add_topic('final', OPTIONS,
           'Indicates that no further options are shown after this one if it is\n'
           'passed on the command line. Defaults to false. Mostly used for --help\n'
           'and --version',
           'final: <BOOL>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['-h', '--help']
    final: true
""",
           see_also=[
               ('hidden', 'Exclude an option from the suggestions'),
           ])

_add_topic('hidden', OPTIONS,
           'Specifies whether an option should be excluded from the auto-completion\n'
           'suggestions, though it remains usable when typed manually. Defaults to\n'
           'false.',
           'hidden: <BOOL>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--deprecated']
    hidden: true
""",
           see_also=[
               ('repeatable', 'Allow an option to be suggested multiple times'),
           ])

_add_topic('groups', OPTIONS,
           'Add this option into the specified groups. Multiple options from the same\n'
           'group cannot be completed at once, useful for mutually exclusive options',
           'groups: ["<GROUP>", ...]',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--foreground']
    groups: ['mode']

  - option_strings: ['--background']
    groups: ['mode']
""")

_add_topic('has_option', CONDITIONALS,
           'Checks if one or more specified options have been provided on the\n'
           'command line. The options used inside the condition have also to be\n'
           'defined as options',
           'has_option OPTION...',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: 'has_option --foo --bar --baz'

  - option_strings: ['--foo', '--bar', '--baz']
""")

_add_topic('option_is', CONDITIONALS,
           'Checks if one or more specified options have been set to a specific\n'
           'value. If ANY is specified, the match succeeds if any of the found\n'
           'options matches; otherwise, only the last option is checked. NOCASE\n'
           'performs a case-insensitive match. The options used inside the condition\n'
           'have also to be defined as options',
           'option_is [ANY] [NOCASE] OPTION... -- VALUE...',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: 'option_is --foo --bar --baz -- value1 value2 value3'

  - option_strings: ['--foo', '--bar', '--baz']
    complete: ['none']
""")

_add_topic('option_match', CONDITIONALS,
           'Checks if one or more specified options match an extended regular\n'
           'expression. If ANY is specified, the match succeeds if any of the found\n'
           'options matches; otherwise, only the last option is checked. NOCASE\n'
           'performs a case-insensitive match. The options used inside the condition\n'
           'have also to be defined as options',
           'option_match [ANY] [NOCASE] OPTION... -- REGEX',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: "option_match NOCASE --foo --bar -- 'foo[0-9]+'"

  - option_strings: ['--foo', '--bar']
    complete: ['none']
""")

_add_topic('positional_count', CONDITIONALS,
           'Checks the number of given positionals on the command line.',
           'positional_count OPERATOR NUMBER',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: 'positional_count >= 1'

positionals:
  - number: 1
    repeatable: true
""")

_add_topic('positional_contains', CONDITIONALS,
           'Checks if a positional has a specific value. NOCASE performs a case-\n'
           'insensitive match',
           'positional_contains [NOCASE] NUMBER VALUES...',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: 'positional_contains 1 foo bar'

positionals:
  - number: 1
""")

_add_topic('positional_match', CONDITIONALS,
           'Checks if a positional matches an extended regular expression. NOCASE\n'
           'performs a case-insensitive match',
           'positional_match [NOCASE] NUMBER REGEX',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--conditional']
    when: "positional_match NOCASE 1 'foo[0-9]+'"

positionals:
  - number: 1
""")

_WHEN_SEE_ALSO = [
    ('has_option', 'Whether specified options are present'),
    ('option_is', 'Whether an option is set to a specific value'),
    ('option_match', 'Whether an option value matches a regular expression'),
    ('positional_count', 'Whether the positional count matches'),
    ('positional_contains', 'Whether a positional has a specific value'),
    ('positional_match', 'Whether a positional matches a regular expression'),
]

_add_topic('when', OPTIONS,
           'Only enable this option or positional argument if the condition\n'
           'evaluates to true. Multiple conditions can be combined with && (AND), ||\n'
           '(OR) and ! (NOT) and grouped with parentheses',
           'when: "<CONDITION>"',
           see_also=_WHEN_SEE_ALSO,
           example=r"""
prog: 'example'
options:
  - option_strings: ['--background']

  - option_strings: ['--pid-file']
    when: 'has_option --background'
""")

_add_topic('capture', OPTIONS,
           'Specify the variable where the value should be captured. The captured\n'
           'variable is always an array, containing one element for each occurrence\n'
           'of the option or positional argument. In Fish, captured variables are\n'
           'stored as global variables; use distinctive names, e.g. with a leading\n'
           'underscore',
           'capture: "<VARIABLE>"',
           example=r"""
prog: 'my_db_tool'
options:
  - option_strings: ['--database', '-d']
    complete: ['choices', ['mysql', 'postgres', 'sqlite']]
    capture: '_MYDBTOOL_DATABASE'
""")

_add_topic('long_opt_arg_sep', OPTIONS,
           'Specifies which separators are used for delimiting a long option from\n'
           'its argument:\n\n'
           'space:  only the form `--option argument`\n'
           'equals: only the form `--option=argument`\n'
           'both:   both forms',
           'long_opt_arg_sep: "space|equals|both"',
           example=r"""
prog: 'example'
options:
  - option_strings: ['--name']
    complete: ['none']
    long_opt_arg_sep: 'equals'
""")

_add_topic('wraps', COMMANDLINE,
           'Inherit completion behaviour of another command. Cannot be used in a\n'
           'subcommand definition',
           'wraps: "<PROGRAM>"',
           example=r"""
prog: 'example'
wraps: 'sudo'
""")

_add_topic('options', COMMANDLINE,
           'A list of options the program accepts',
           'options:\n  - <OPTION>',
           example=r"""
prog: 'example'
options:
  - option_strings: ['-v', '--verbose']
""",
           see_also=[
               ('option_strings', 'The option strings of an option'),
               ('complete', 'Method used to complete the argument'),
           ])

_add_topic('positionals', COMMANDLINE,
           'A list of positional arguments the program accepts',
           'positionals:\n  - <POSITIONAL>',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    complete: ['file']
    metavar: 'FILE'
""",
           see_also=[
               ('number', 'The order of a positional argument'),
               ('complete', 'Method used to complete the argument'),
           ])

_add_topic('repeatable', POSITIONALS,
           'Indicates whether an option or positional argument can be repeated.\n'
           'Defaults to false. A repeatable positional argument must be the last\n'
           'positional argument and cannot be used if the command has subcommands',
           'repeatable: <BOOL>',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    metavar: 'FILE'
    repeatable: true
""")

_add_topic('complete', POSITIONALS,
           'Defines the method used to provide possible completions for the\n'
           'argument. If not set, an option does not take an argument; a positional\n'
           'argument defaults to ["none"]. Use ["none"] if an argument is expected\n'
           'but no specific completion method applies',
           'complete: <COMPLETE ACTION>',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    complete: ['file']
""")

_add_topic('nosort', POSITIONALS,
           'Do not sort completion suggestions alphabetically; keep them in the\n'
           'order generated by the completer. Defaults to false',
           'nosort: <BOOL>',
           example=r"""
prog: 'example'
positionals:
  - number: 1
    complete: ['choices', ['zebra', 'cat', 'monkey']]
    nosort: true
""")

_add_topic('when', POSITIONALS,
           'Only enable this option or positional argument if the condition\n'
           'evaluates to true. Multiple conditions can be combined with && (AND), ||\n'
           '(OR) and ! (NOT) and grouped with parentheses',
           'when: "<CONDITION>"',
           see_also=_WHEN_SEE_ALSO,
           example=r"""
prog: 'example'
options:
  - option_strings: ['--background']
positionals:
  - number: 1
    metavar: 'PID'
    when: 'has_option --background'
""")

_add_topic('capture', POSITIONALS,
           'Specify the variable where the value should be captured. The captured\n'
           'variable is always an array, containing one element for each occurrence\n'
           'of the option or positional argument. In Fish, captured variables are\n'
           'stored as global variables; use distinctive names, e.g. with a leading\n'
           'underscore',
           'capture: "<VARIABLE>"',
           example=r"""
prog: 'my_tool'
positionals:
  - number: 1
    metavar: 'FILE'
    capture: '_MYTOOL_FILE'
""")


def _make_topic_section(key, formatter):
    r = formatter.bold('TOPIC')
    r += f'\n{formatter.tab}{key}'
    return r


def _make_topic_sub_section(label, text, formatter):
    r = f'{formatter.tab}{formatter.bold(label)}'
    r += '\n'
    r += indent(text, formatter.tab_width * 2)
    return r


def _make_topic_notes_block(notes, formatter):
    bullet = formatter.tab * 2
    r = f'{formatter.tab}{formatter.bold("NOTES")}'
    for note in notes:
        parts = note.split('\n')
        r += f'\n{bullet}- {parts[0]}'
        for part in parts[1:]:
            r += f'\n{bullet}  {part}'
    return r


def _make_topic_see_also(names, formatter):
    if not names:
        return ''

    r = formatter.bold('SEE ALSO')
    r += '\n'
    for name, desc in names:
        r += f'{formatter.tab}{formatter.bold(name)}: {desc}\n'

    return r.rstrip()


def _make_topic_context_section(context, info, formatter):
    parts = []

    synopsis = info.get('synopsis')
    if synopsis:
        parts.append(_make_topic_sub_section('SYNOPSIS', synopsis.strip(),
                                             formatter))

    description = info.get('description')
    if description:
        parts.append(_make_topic_sub_section('DESCRIPTION', description.strip(),
                                             formatter))

    notes = info.get('notes')
    if notes:
        parts.append(_make_topic_notes_block(notes, formatter))

    example = info.get('example')
    if example:
        if formatter.use_colors:
            example = yaml_colorize.colorize(example)
        parts.append(_make_topic_sub_section('EXAMPLE', example.strip(),
                                       formatter))

    return formatter.bold(context) + '\n' + '\n\n'.join(parts)


def print_help_for_topic(key, use_colors):
    '''Print a manual for the definition file key `key`.'''

    contexts = TOPICS[key]
    formatter = TerminalFormatter(use_colors, 4)

    r = [_make_topic_section(key, formatter)]

    for context, info in contexts.items():
        r.append(_make_topic_context_section(context, info, formatter))

    also = []
    for info in contexts.values():
        for item in info.get('see_also', []):
            if item not in also:
                also.append(item)

    s = _make_topic_see_also(also, formatter)
    if s:
        r.append(s)

    print()
    print('\n\n'.join(l for l in r if l))
    print()


def _make_topic_overview(use_colors):
    formatter = TerminalFormatter(use_colors, 4)

    r = [formatter.bold('AVAILABLE TOPICS')]

    completers_list = [
        name for name, module in completers.load_all().items()
        if not getattr(module, 'HIDDEN', False)
    ]
    r.append(formatter.bold('COMPLETERS')
             + '\n'
             + indent(join_with_wrap(' ', '\n', 40, completers_list), 4))

    for label in (COMMANDLINE, OPTIONS, POSITIONALS, CONDITIONALS):
        keys = sorted(k for k in TOPICS if label in TOPICS[k])
        r.append(formatter.bold(label)
                 + '\n'
                 + indent(join_with_wrap(' ', '\n', 40, keys), 4))

    return '\n\n'.join(r)
