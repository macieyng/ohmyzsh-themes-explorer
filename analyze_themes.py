#!/usr/bin/env python3

import os
import re
import json
from pathlib import Path

def extract_colors(content):
    colors = set()

    color_patterns = [
        r'%\{?\$fg(?:_bold)?\[([a-zA-Z]+)\]\}?',
        r'%F\{([a-zA-Z0-9]+)\}',
        r'FG\[(\d{3})\]',
        r'%K\{([a-zA-Z]+)\}',
        r'fg\[([a-zA-Z]+)\]',
        r'bg\[([a-zA-Z]+)\]',
    ]

    for pattern in color_patterns:
        matches = re.findall(pattern, content)
        colors.update(matches)

    return list(colors)

def analyze_theme(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    theme_name = Path(file_path).stem

    features = {
        'name': theme_name,
        'features': {},
        'colors': [],
        'special_chars': False,
        'multiline': False
    }

    feature_checks = {
        'git': [
            'git_prompt_info', 'parse_git_dirty', 'git_current_branch',
            'git_prompt_status', 'GIT_PROMPT', 'vcs_info'
        ],
        'virtualenv': ['virtualenv', 'VIRTUAL_ENV', 'conda', 'CONDA_DEFAULT_ENV', 'pyenv'],
        'ruby': ['ruby_prompt_info', 'rvm', 'rbenv', 'RVM', 'RUBY'],
        'node': ['node', 'nvm', 'NODE_VERSION', 'npm'],
        'time': ['%T', '%t', '%D', '%d', '%W', 'date', 'time'],
        'username': ['%n', '%N', 'USERNAME', 'USER'],
        'hostname': ['%m', '%M', 'HOSTNAME', 'HOST'],
        'exit_code': ['%?', 'RETVAL', 'return_code', 'exit_status'],
        'directory': ['%~', '%/', '%c', 'PWD', 'pwd'],
        'jobs': ['%j', 'jobs'],
        'battery': ['battery', 'BATTERY'],
        'aws': ['AWS_PROFILE', 'aws_prompt'],
        'docker': ['docker', 'DOCKER'],
        'kubernetes': ['kubectl', 'k8s', 'kube', 'KUBE'],
        'terraform': ['terraform', 'tf_prompt'],
        'mercurial': ['hg_prompt', 'mercurial', 'HG'],
        'svn': ['svn', 'SVN', 'subversion'],
    }

    for feature, patterns in feature_checks.items():
        for pattern in patterns:
            if pattern in content:
                features['features'][feature] = True
                break

    features['colors'] = extract_colors(content)

    if '╭' in content or '╰' in content or '┌' in content or '└' in content:
        features['multiline'] = True

    if '' in content or '' in content or '➜' in content or '⚡' in content:
        features['special_chars'] = True

    if 'powerline' in content.lower() or 'SEGMENT_SEPARATOR' in content:
        features['powerline'] = True

    if 'RPROMPT' in content or 'RPS1' in content:
        features['right_prompt'] = True

    return features

def main():
    themes_dir = '.themes'
    themes_data = []

    for theme_file in Path(themes_dir).glob('*.zsh-theme'):
        try:
            theme_info = analyze_theme(theme_file)
            themes_data.append(theme_info)
        except Exception as e:
            print(f"Error processing {theme_file}: {e}")

    with open('themes_data.json', 'w') as f:
        json.dump(themes_data, f, indent=2)

    print(f"Analyzed {len(themes_data)} themes")
    print(f"Data saved to themes_data.json")

if __name__ == '__main__':
    main()