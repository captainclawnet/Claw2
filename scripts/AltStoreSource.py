"""Add an iOS release to the AltStore Classic / SideStore source of captainclawnet/Claw2.

Mirrored to the builds repository as scripts/AltStoreSource.py. The release workflow
runs it after publishing a release; the source is served from the repository's main
branch at https://raw.githubusercontent.com/captainclawnet/Claw2/main/altstore.json.
Format: https://faq.altstore.io/developers/make-a-source
"""
import argparse
import json
import re
from pathlib import Path

KEEP_VERSIONS = 10
SITE = 'https://captainclawnet.github.io/Claw2/'


def source_template(bundle_id):
    return {
        'name': 'Claw 2',
        'identifier': 'net.captainclaw.claw2.source',
        'subtitle': 'Captain Claw, rebuilt for modern devices.',
        'website': SITE,
        'iconURL': SITE + 'icons/claw-512.png',
        'tintColor': '#C8102E',
        'apps': [{
            'name': 'Claw 2',
            'bundleIdentifier': bundle_id,
            'developerName': 'Claw 2',
            'subtitle': 'Captain Claw, rebuilt.',
            'localizedDescription': 'A modern port of Captain Claw with online multiplayer, '
                                    'custom levels and touch controls. Game assets download on first launch.',
            'iconURL': SITE + 'icons/claw-512.png',
            'tintColor': '#C8102E',
            'category': 'games',
            'appPermissions': {'entitlements': [], 'privacy': {}},
            'versions': [],
        }],
        'news': [],
    }


def update(source, args):
    if not re.fullmatch(r'\d+\.\d+\.\d+', args.version):
        raise ValueError('Version must be MAJOR.MINOR.PATCH')
    if not args.ipa_url.startswith('https://github.com/captainclawnet/Claw2/releases/download/v' + args.version + '/'):
        raise ValueError('Unexpected IPA URL')
    apps = [app for app in source.get('apps', []) if app.get('bundleIdentifier') == args.bundle_id]
    if not apps:
        source = source_template(args.bundle_id)
        apps = source['apps']
    app = apps[0]
    privacy = json.loads(args.privacy) if args.privacy else {}
    if not isinstance(privacy, dict):
        raise ValueError('Privacy must be a JSON object of usage descriptions')
    # AltStore refuses to install when these differ from the IPA.
    app['appPermissions'] = {'entitlements': [], 'privacy': privacy}
    entry = {
        'version': args.version,
        'buildVersion': args.build_version,
        'date': args.date,
        'downloadURL': args.ipa_url,
        'size': args.size,
        'minOSVersion': args.min_os,
        'localizedDescription': 'Claw 2 ' + args.version + '. Release notes: '
                                'https://github.com/captainclawnet/Claw2/releases/tag/v' + args.version,
    }
    versions = [v for v in app.get('versions', []) if v.get('version') != args.version]
    app['versions'] = ([entry] + versions)[:KEEP_VERSIONS]
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='Existing source JSON; omitted or missing starts a new one')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--version', required=True)
    parser.add_argument('--build-version', required=True)
    parser.add_argument('--bundle-id', required=True)
    parser.add_argument('--min-os', required=True)
    parser.add_argument('--privacy', default='{}', help='JSON object of Info.plist *UsageDescription keys')
    parser.add_argument('--ipa-url', required=True)
    parser.add_argument('--size', type=int, required=True)
    parser.add_argument('--date', required=True, help='ISO 8601 date, for example 2026-12-16')
    args = parser.parse_args()
    source = json.loads(args.source.read_text(encoding='utf-8')) if args.source and args.source.is_file() else {}
    result = update(source, args)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
