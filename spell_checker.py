
import os
import re
from spellchecker import SpellChecker
import ast

def find_files(directory, extensions):
    """Find all files with given extensions in a directory."""
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(extensions):
                yield os.path.join(root, file)

def extract_text_from_py(filepath):
    """Extract comments and docstrings from a Python file."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Extract docstrings
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                if ast.get_docstring(node):
                    yield ast.get_docstring(node)
    except Exception:
        pass # Ignore parsing errors

    # Extract comments
    for line in content.splitlines():
        if line.strip().startswith('#'):
            yield line.strip()[1:]

def extract_text_from_md(filepath):
    """Extract text from a Markdown file, ignoring code blocks."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Remove code blocks
    content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
    content = re.sub(r'`[^`]*`', '', content)
    yield content

def spell_check():
    """Perform a spell check on all .md and .py files."""
    spell = SpellChecker()

    known_words = {
        'api', 'args', 'argumentparser', 'argv', 'async', 'asynccheckpointprocess',
        'asyncfinalizablecheckpointio', 'asyncrequest', 'autocheckpoint', 'backend', 'badput',
        'basicconfig', 'blogpost', 'bool', 'bsd', 'checkpointexception', 'checkpointing',
        'checkpointio', 'childfailederror', 'ckpt', 'cla', 'cli', 'cmd', 'commonstatedict',
        'comp', 'config', 'configs', 'cpu', 'cuda', 'dataclass', 'dataloader',
        'dataset', 'dcp', 'ddp', 'deduplication', 'def', 'defaultlogsspecs', 'defs',
        'devicemesh', 'devicestate', 'dict', 'diff', 'diffs', 'dirpath', 'dist',
        'distributedasynccaller', 'dockerfile', 'docstrings', 'dont', 'dtensor', 'elasticagent',
        'ema', 'entrypoint', 'entrypoints', 'env', 'envs', 'etc', 'etcd', 'exp', 'ext',
        'filenotfounderror', 'filesystem', 'filesystems', 'filesystemwriterasync', 'fixme',
        'flexibleloadplanner', 'fmt', 'foo', 'foobar', 'forkserver', 'fqdn', 'fsync',
        'func', 'functionalities', 'gclient', 'gcloud', 'gcs', 'github', 'gke', 'gloo',
        'goodput', 'goodputcalculator', 'gpu', 'gpus', 'heartbeating', 'hifen', 'html',
        'https', 'hypercomputer', 'idx', 'inclusterlocalcheckpointio', 'init', 'int',
        'isnt', 'iso', 'joinablequeue', 'json', 'kubernetes', 'kwargs', 'launchconfig',
        'lifecycle', 'llc', 'llm', 'loadcommonstrategy', 'loadplan', 'loadshardedstrategy',
        'localelasticagent', 'localhost', 'localnonpersistentobject', 'logrecord', 'logsspecs',
        'lookup', 'mcore', 'mcoreloadplanner', 'mds', 'megatron', 'megatroncommoverlapcallback',
        'metadata', 'minckptoverheadcheckpointio', 'mins', 'modelcheckpoint', 'modelconfig',
        'mpi', 'multi', 'mypy', 'nemo', 'noop', 'nvidia', 'nvrx', 'obj', 'opensource',
        'org', 'parallelization', 'param', 'pcontext', 'persistentcheckpointprocessio',
        'pid', 'png', 'postprocessing', 'pre', 'preload', 'preloading', 'preprocess',
        'preprocessing', 'processgroup', 'ptl', 'pyt', 'pytorch', 'pytree', 'quickstart',
        'rdzv', 'readme', 'recv', 'redezvous', 'refactoring', 'regex', 'rendezvousgracefulexiterror',
        'replicationcoordinator', 'replicationloadplanner', 'repo', 'resharding', 'restarter',
        'runtime', 'savecommonstrategy', 'saveplan', 'saveplanner', 'saveshardedstrategy',
        'serializer', 'sharded', 'shardedbase', 'shardedobject', 'shardedobjects',
        'shardedstatedict', 'shardedtensor', 'shardedtensors', 'sigkill', 'signup',
        'sigprof', 'sigterm', 'spdx', 'statedict', 'stateful', 'str', 'stricthandling',
        'subfolder', 'subfolders', 'subprocess', 'subprocesses', 'supervisorconfig',
        'symlink', 'symlinks', 'sys', 'tcp', 'tcpstore', 'tensorreformulationmetadata',
        'timestamp', 'timestamps', 'tmp', 'todo', 'tokenize', 'topk', 'torchelastic',
        'torchelasticstatuslogentry', 'torchrun', 'transformerlayertpoverlapcfg', 'tuple',
        'ucx', 'untyped', 'upscaling', 'usr', 'utc', 'utils', 'valueerror', 'versioned',
        'wgrads', 'workerspec', 'workerstate', 'workflow', 'writebucket', 'writeresult',
        'www', 'xid', 'yaml', 'fsdp'
    }
    spell.word_frequency.load_words(known_words)

    errors = {}

    files_to_check = list(find_files('.', ('.py', '.md')))

    for filepath in files_to_check:
        if filepath.endswith('.py'):
            text_generator = extract_text_from_py(filepath)
        else:
            text_generator = extract_text_from_md(filepath)

        for text in text_generator:
            # Tokenize the text
            words = re.findall(r'\b[a-z\']+\b', text.lower())

            misspelled = spell.unknown(words)

            for word in misspelled:
                if not any(char.isdigit() for char in word) and len(word) > 2: # simple filter
                    if word not in errors:
                        errors[word] = set()
                    errors[word].add(filepath)

    with open('spelling_errors.md', 'w') as f:
        f.write('# Spelling Errors Report\n\n')
        if not errors:
            f.write('No spelling errors found.\n')
        else:
            for word in sorted(errors.keys()):
                f.write(f'## {word}\n')
                for path in sorted(list(errors[word])):
                    f.write(f'- {path}\n')
                f.write('\n')

if __name__ == '__main__':
    spell_check()
