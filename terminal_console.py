#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent
CONFIG_DIR = BASE_DIR / 'config'
CONFIG_PATH = CONFIG_DIR / 'terminal_config.json'

DEFAULTS: Dict[str, Any] = {
    'api_key': '',
    'model': 'gpt-4o-mini',
    'count': 10,
    'workers': 2,
    'max_retries': 1,
    'case_timeout_sec': 90,
    'selection_mode': 'stratified',
    'single_turn_review': True,
    'output_dir': '/mnt/c/Users/Administrator/Desktop/mas_outputs',
    'use_proxy': True,
    'proxy_port': 7890,
}


def load_config() -> Dict[str, Any]:
    if not CONFIG_PATH.exists():
        return dict(DEFAULTS)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
    except Exception:
        return dict(DEFAULTS)
    merged = dict(DEFAULTS)
    merged.update(data)
    return merged


def save_config(cfg: Dict[str, Any]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')


def prompt_input(label: str, current: Any, cast=str):
    raw = input(f'{label} [{current}]: ').strip()
    if raw == '':
        return current
    try:
        return cast(raw)
    except Exception:
        print(f'[WARN] invalid value, keep current: {current}')
        return current


def ask_yes_no(prompt: str, default_yes: bool = True) -> bool:
    suffix = '[Y/n]' if default_yes else '[y/N]'
    raw = input(f'{prompt} {suffix}: ').strip().lower()
    if raw == '':
        return default_yes
    return raw in ('y', 'yes')


def configure(cfg: Dict[str, Any]) -> Dict[str, Any]:
    print('\n=== 配置界面 ===')
    print('直接回车保持当前值。')

    existing_key = cfg.get('api_key', '')
    key_view = '******' if existing_key else '(empty)'
    new_key = prompt_input('OpenAI API Key', key_view, str)
    if new_key == '******':
        new_key = existing_key
    cfg['api_key'] = new_key

    cfg['model'] = prompt_input('模型（可改成任意模型ID）', cfg['model'], str)
    cfg['count'] = prompt_input('默认测试次数', cfg['count'], int)
    cfg['workers'] = prompt_input('并发 workers', cfg['workers'], int)
    cfg['max_retries'] = prompt_input('失败重试次数', cfg['max_retries'], int)
    cfg['case_timeout_sec'] = prompt_input('单条超时(秒)', cfg['case_timeout_sec'], int)
    cfg['selection_mode'] = prompt_input('抽样模式(random/stratified)', cfg['selection_mode'], str)
    cfg['single_turn_review'] = str(prompt_input('单轮审查(true/false)', str(cfg['single_turn_review']).lower(), str)).lower() == 'true'
    cfg['output_dir'] = prompt_input('结果输出目录(建议 /mnt/c/... )', cfg['output_dir'], str)
    cfg['use_proxy'] = str(prompt_input('启用WSL->Windows代理(true/false)', str(cfg['use_proxy']).lower(), str)).lower() == 'true'
    cfg['proxy_port'] = prompt_input('代理端口', cfg['proxy_port'], int)

    save_config(cfg)
    print(f'[DONE] 已保存配置: {CONFIG_PATH}')
    return cfg


def detect_windows_ip() -> str:
    cmd = "ip route show default | awk '/default/ {print $3}'"
    ip = subprocess.check_output(cmd, shell=True, text=True).strip()
    if not ip:
        raise RuntimeError('cannot detect windows gateway ip from WSL')
    return ip


def run_experiment(cfg: Dict[str, Any]) -> int:
    if not cfg.get('api_key'):
        print('[ERROR] API Key 为空，请先按 C 进入配置。')
        return 2

    model_raw = input(f"本次模型 [{cfg['model']}]: ").strip()
    model = model_raw if model_raw else str(cfg['model'])

    count_raw = input(f"本次测试次数 [{cfg['count']}]: ").strip()
    count = int(count_raw) if count_raw else int(cfg['count'])

    env = os.environ.copy()
    env['OPENAI_API_KEY'] = cfg['api_key']

    if cfg.get('use_proxy'):
        win_ip = detect_windows_ip()
        proxy = f"http://{win_ip}:{int(cfg.get('proxy_port', 7890))}"
        env['http_proxy'] = proxy
        env['https_proxy'] = proxy
        print(f'[INFO] proxy enabled: {proxy}')

    output_dir = str(cfg.get('output_dir') or DEFAULTS['output_dir'])
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(BASE_DIR / 'mas_batch_runner.py'),
        '--engine', 'autogen',
        '--model', model,
        '--count', str(count),
        '--workers', str(int(cfg['workers'])),
        '--max-retries', str(int(cfg['max_retries'])),
        '--case-timeout-sec', str(int(cfg['case_timeout_sec'])),
        '--selection-mode', str(cfg['selection_mode']),
        '--local-export-dir', output_dir,
    ]
    if bool(cfg.get('single_turn_review', True)):
        cmd.append('--single-turn-review')

    print('\n=== 开始测试 ===')
    print('[CMD] ' + ' '.join(cmd))
    result = subprocess.run(cmd, cwd=str(BASE_DIR), env=env)

    if result.returncode == 0:
        print(f'[DONE] 本次导出目录: {output_dir}')
    else:
        print(f'[ERROR] 执行失败，退出码: {result.returncode}')
    return result.returncode


def show_config(cfg: Dict[str, Any]) -> None:
    safe = dict(cfg)
    if safe.get('api_key'):
        safe['api_key'] = str(safe['api_key'])[:10] + '...'
    print('\n=== 当前配置 ===')
    print(json.dumps(safe, ensure_ascii=False, indent=2))
    print(f'配置文件: {CONFIG_PATH}')


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description='MAS terminal launcher')
    p.add_argument('--setup-run', action='store_true', help='Open config wizard, save, then start run immediately.')
    p.add_argument('--setup-only', action='store_true', help='Open config wizard and save only.')
    return p.parse_args()


def main() -> int:
    args = parse_args()
    cfg = load_config()

    if args.setup_only:
        configure(cfg)
        return 0

    if args.setup_run:
        cfg = configure(cfg)
        return run_experiment(cfg)

    print('MAS Terminal Console')
    print('C=配置  V=查看配置  R=开始测试  Q=退出  (回车=R)')

    while True:
        choice = input('\n选择操作 [C/V/R/Q]: ').strip().lower() or 'r'
        if choice == 'c':
            cfg = configure(cfg)
            if ask_yes_no('配置已保存，是否立即开始测试？', default_yes=True):
                run_experiment(cfg)
        elif choice == 'v':
            show_config(cfg)
        elif choice == 'r':
            run_experiment(cfg)
        elif choice == 'q':
            return 0
        else:
            print('无效输入，请输入 C/V/R/Q。')


if __name__ == '__main__':
    raise SystemExit(main())
