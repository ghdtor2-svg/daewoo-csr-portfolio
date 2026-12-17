#!/usr/bin/env python3
"""Render editable JSON and the existing template as a static Netlify site."""
from pathlib import Path
from html import escape
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public'


def text(value):
    if not isinstance(value, str):
        raise ValueError('문자열을 입력해 주세요.')
    return escape(value, quote=True)


def image_path(value):
    path = ROOT / value
    if not value.startswith('assets/images/') or not path.resolve().is_relative_to((ROOT / 'assets/images').resolve()) or not path.is_file():
        raise ValueError(f'이미지 파일을 찾을 수 없습니다: {value}')
    return text(value)


def render_project(project, number):
    title = text(project['title'])
    identity = project['id']
    if not re.fullmatch(r'[a-z0-9-]+', identity):
        raise ValueError('잘못된 사업 id')
    media = ''
    if project.get('image'):
        alt = text(project.get('imageAlt') or project['title'])
        media = f'''<button class="cover" aria-label="{title} 사진 확대">
        <img src="{image_path(project['image'])}" alt="{alt}" loading="lazy"></button>'''
    credit = project.get('imageCredit')
    source = ''
    if credit:
        if not credit['url'].startswith('https://'):
            raise ValueError('사진 출처 주소를 확인하세요.')
        source = f'<a class="credit" href="{text(credit["url"])}" target="_blank" rel="noopener noreferrer">{text(credit["label"])}</a>'
    fields = ''.join(f'<dt>{text(f["label"])}</dt><dd>{text(f["value"])}</dd>' for f in project['fields'])
    video = ''
    if project.get('video'):
        info = project['video']
        video_id = info['id']
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', video_id):
            raise ValueError('YouTube 영상 ID를 확인하세요.')
        video = f'''<a href="https://www.youtube.com/watch?v={video_id}" target="_blank" rel="noopener noreferrer">{text(info['title'])} ↗</a>
        <iframe src="https://www.youtube.com/embed/{video_id}" title="{text(info['title'])}" loading="lazy" allowfullscreen></iframe>'''
    return f'''<article id="{identity}">{media}
    <details><summary>{title}</summary><div class="description"><strong>{text(project['category'])}</strong>
    <dl>{fields}</dl><p>{text(project['description'])}</p>{video}</div></details>{source}</article>'''


def render_story(story):
    return f'''<details><summary>{text(story['title'])}</summary>
    <p>{text(story['description'])}</p></details>'''


def main():
    site = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
    projects = json.loads((ROOT / 'content/projects.json').read_text(encoding='utf-8'))
    if not projects:
        raise ValueError('사업을 하나 이상 입력해 주세요.')
    ids = [project['id'] for project in projects]
    if len(ids) != len(set(ids)):
        raise ValueError('사업 id가 중복되었습니다.')
    values = {key: text(value) for key, value in site.items()}
    stories = json.loads((ROOT / 'content/stories.json').read_text(encoding='utf-8'))
    values['stories'] = '\n'.join(render_story(story) for story in stories)
    values['projectCount'] = str(len(projects))
    values['projects'] = '\n'.join(render_project(project, i + 1) for i, project in enumerate(projects))
    template = (ROOT / 'templates/index.html').read_text(encoding='utf-8')
    rendered = re.sub(r'\{\{(\w+)\}\}', lambda match: values[match[1]], template)
    # Validate all local photo references before replacing previous output.
    for source in re.findall(r'<img[^>]*src="([^"]+)"', rendered):
        image_path(source)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / 'assets', OUT / 'assets')
    (OUT / 'index.html').write_text(rendered, encoding='utf-8')
    print(f'빌드 완료: public/index.html (사업 {len(projects)}개)')


if __name__ == '__main__':
    main()

