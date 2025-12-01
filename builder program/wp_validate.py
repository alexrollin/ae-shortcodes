import argparse
import base64
import json
import os
import time
from urllib import request, error
import re
import subprocess

def read(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def list_harvests(dir_path):
    try:
        return [os.path.join(dir_path, f) for f in os.listdir(dir_path) if f.endswith('.json')]
    except Exception:
        return []

def pick_plugin_file(plugin):
    harvest_dir = os.path.join('harvests')
    files = list_harvests(harvest_dir)
    candidates = []
    for fp in files:
        try:
            with open(fp, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if str(data.get('plugin', {}).get('name')) == plugin:
                    candidates.append((fp, os.path.getmtime(fp)))
        except Exception:
            continue
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0]

def build_shortcodes_map(data):
    out = {}
    for sc in data.get('shortcodes', []):
        out[sc.get('name')] = sc
    return out

def merge_defaults(sc, overrides):
    params = sc.get('parameters', {})
    defaults = {}
    for k, v in params.items():
        if 'default' in v:
            defaults[k] = v['default']
    merged = dict(defaults)
    if overrides:
        for pair in overrides.split(';'):
            if not pair.strip():
                continue
            if '=' in pair:
                kk, vv = pair.split('=', 1)
                merged[kk.strip()] = vv.strip()
    return merged

def serialize_shortcode(name, values):
    parts = []
    for k, v in values.items():
        if v is None or str(v).strip() == '':
            continue
        parts.append(f"{k}=\"{v}\"")
    return f"[{name} " + " ".join(parts) + "]"

def wrap_block(shortcode):
    return "<!-- wp:shortcode -->\n" + shortcode + "\n<!-- /wp:shortcode -->"

def basic_auth_header(user, app_password):
    token = base64.b64encode((user + ':' + app_password).encode('utf-8')).decode('utf-8')
    return {'Authorization': 'Basic ' + token}

def http_json(url, method, headers, payload):
    body = json.dumps(payload).encode('utf-8')
    req = request.Request(url, data=body, method=method)
    for k, v in headers.items():
        req.add_header(k, v)
    req.add_header('Content-Type', 'application/json; charset=utf-8')
    try:
        with request.urlopen(req) as resp:
            data = resp.read().decode('utf-8')
            return resp.getcode(), json.loads(data)
    except error.HTTPError as e:
        try:
            msg = e.read().decode('utf-8')
            return e.code, json.loads(msg)
        except Exception:
            return e.code, {'error': str(e)}
    except Exception as e:
        return 0, {'error': str(e)}

def http_get(url):
    try:
        with request.urlopen(url) as resp:
            data = resp.read().decode('utf-8')
            return resp.getcode(), data
    except error.HTTPError as e:
        try:
            msg = e.read().decode('utf-8')
            return e.code, msg
        except Exception:
            return e.code, ''
    except Exception as e:
        return 0, str(e)

def slugify(text):
    s = re.sub(r"[^a-zA-Z0-9]+", "_", str(text).strip().lower()).strip("_")
    return s or "site"

def load_sites(path='sites.json'):
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def save_sites(data, path='sites.json'):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
            return True
    except Exception:
        return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plugin', default='geodirectory')
    ap.add_argument('--shortcode', default='')
    ap.add_argument('--overrides', default='')
    ap.add_argument('--as-block', action='store_true')
    ap.add_argument('--title', default='GD Listings Validation')
    ap.add_argument('--status', default='draft')
    ap.add_argument('--publish', action='store_true')
    ap.add_argument('--wp-url', default=os.environ.get('WP_URL', ''))
    ap.add_argument('--wp-user', default=os.environ.get('WP_USER', ''))
    ap.add_argument('--wp-app-password', default=os.environ.get('WP_APP_PASSWORD', ''))
    ap.add_argument('--fetch-post-types', action='store_true')
    ap.add_argument('--fetch-categories', action='store_true')
    ap.add_argument('--fetch-taxonomies', action='store_true')
    ap.add_argument('--fetch-terms', action='store_true')
    ap.add_argument('--post-type', default='')
    ap.add_argument('--taxonomy', default='')
    ap.add_argument('--store-site', action='store_true')
    ap.add_argument('--use-site', default='')
    ap.add_argument('--site-key', default='')
    ap.add_argument('--auth-type', default=os.environ.get('WP_AUTH_TYPE', 'app_password'))
    ap.add_argument('--screenshot', action='store_true')
    ap.add_argument('--screenshot-url', default='')
    ap.add_argument('--screenshot-out', default='gd_validation.png')
    ap.add_argument('--landing', action='store_true')
    ap.add_argument('--listings-post-type', default='gd_place')
    args = ap.parse_args()

    if args.use_site:
        sites = load_sites()
        site = sites.get(args.use_site) or {}
        if site:
            args.wp_url = site.get('url', args.wp_url)
            args.wp_user = site.get('user', args.wp_user)
            auth = site.get('auth', {})
            if auth.get('type') == 'app_password':
                env_var = auth.get('env_var', '')
                if env_var:
                    args.wp_app_password = os.environ.get(env_var, args.wp_app_password)

    hp = pick_plugin_file(args.plugin)
    data = None
    sc_map = {}
    if hp:
        data = json.loads(read(hp))
        sc_map = build_shortcodes_map(data)
    name = args.shortcode if args.shortcode else 'gd_listings'
    content = ''
    if args.landing:
        blocks = []
        # Categories
        sc1 = '[gd_categories]'
        # Listings
        sc2 = '[gd_listings post_type="' + (args.listings_post_type if hasattr(args, 'listings_post_type') else 'gd_place') + '"]'
        # Locations
        sc3 = '[gd_locations]'
        blocks.append(wrap_block(sc1) if args.as_block else sc1)
        blocks.append(wrap_block(sc2) if args.as_block else sc2)
        blocks.append(wrap_block(sc3) if args.as_block else sc3)
        content = "\n\n".join(blocks)
    else:
        if sc_map:
            if name not in sc_map:
                print('Shortcode not found in harvest')
                return
            sc = sc_map[name]
            merged = merge_defaults(sc, args.overrides)
            shortcode = serialize_shortcode(name, merged)
            content = wrap_block(shortcode) if args.as_block else shortcode

    if args.store_site:
        base = args.wp_url.rstrip('/')
        rest = base + '/wp-json'
        code_root, data_root = http_get(rest)
        site_name = ''
        if code_root == 200:
            try:
                obj = json.loads(data_root)
            except Exception:
                obj = {}
            site_name = obj.get('name', '')
        key = args.site_key or slugify(site_name or base)
        env_var = ''
        if args.auth_type == 'app_password':
            env_var = 'WP_APP_PASSWORD__' + slugify(args.wp_user) + '__' + slugify(site_name or base)
        sites = load_sites()
        sites[key] = {
            'name': site_name or base,
            'url': base,
            'rest_base': rest,
            'user': args.wp_user,
            'auth': {'type': args.auth_type, 'env_var': env_var}
        }
        if save_sites(sites):
            print(json.dumps({'stored_site': key, 'env_var': env_var}, indent=2))
        else:
            print('Failed to store site metadata')
        return

    if not args.wp_url or not args.wp_user or not args.wp_app_password:
        print('Missing WP credentials')
        print('Set WP_URL, WP_USER, WP_APP_PASSWORD env vars or pass flags')
        print('Shortcode preview:')
        print(content)
        return

    base = args.wp_url.rstrip('/')
    headers = basic_auth_header(args.wp_user, args.wp_app_password)

    code_root, data_root = http_get(base + '/wp-json')
    if code_root != 200:
        print('WP REST not reachable', code_root)
        return

    if args.fetch_post_types:
        code_types, types_json = http_get(base + '/wp-json/wp/v2/types')
        if code_types == 200:
            items = []
            try:
                obj = json.loads(types_json)
            except Exception:
                obj = {}
            for k, v in obj.items():
                if k.startswith('gd_'):
                    items.append({'slug': k, 'name': v.get('name', '')})
            print(json.dumps({'post_types': items}, indent=2))
        else:
            print('Fetch post types failed', code_types)

    if args.fetch_categories:
        if not args.post_type:
            print('Missing --post-type for categories fetch')
        else:
            code_pt, pt_json = http_get(base + '/wp-json/geodir/v2/types/' + args.post_type)
            rest_base = ''
            if code_pt == 200:
                try:
                    pt_obj = json.loads(pt_json)
                except Exception:
                    pt_obj = {}
                rest_base = pt_obj.get('rest_base', '')
            if not rest_base:
                print('Fetch categories failed', 404)
            else:
                url = base + '/wp-json/geodir/v2/' + rest_base + '/categories/?per_page=100'
                code_cats, cats_json = http_get(url)
            if code_cats == 200:
                try:
                    arr = json.loads(cats_json)
                except Exception:
                    arr = []
                items = []
                for c in arr:
                    items.append({'id': str(c.get('id')), 'slug': c.get('slug', ''), 'name': c.get('name', '')})
                print(json.dumps({'categories': items}, indent=2))
            else:
                print('Fetch categories failed', code_cats)

    if args.fetch_taxonomies:
        url = base + '/wp-json/geodir/v2/taxonomies'
        code_tax, tax_json = http_get(url)
        if code_tax == 200:
            items = []
            try:
                obj = json.loads(tax_json)
            except Exception:
                obj = {}
            for slug, t in obj.items():
                types = t.get('types') or []
                if args.post_type and args.post_type not in types:
                    continue
                items.append({
                    'slug': slug,
                    'name': t.get('name', ''),
                    'hierarchical': bool(t.get('hierarchical', False)),
                    'rest_base': t.get('rest_base', ''),
                    'types': types
                })
            print(json.dumps({'taxonomies': items}, indent=2))
        else:
            print('Fetch taxonomies failed', code_tax)

    if args.fetch_terms:
        if not args.taxonomy:
            print('Missing --taxonomy for terms fetch')
        else:
            t_url = base + '/wp-json/geodir/v2/taxonomies/' + args.taxonomy
            code_t, t_json = http_get(t_url)
            if code_t == 200:
                try:
                    t_obj = json.loads(t_json)
                except Exception:
                    t_obj = {}
                link = ''
                try:
                    links = t_obj.get('_links', {})
                    wp_items = links.get('wp:items', [])
                    if wp_items and isinstance(wp_items, list):
                        link = wp_items[0].get('href', '')
                except Exception:
                    link = ''
                rb = t_obj.get('rest_base', '')
                cpt = rb.split('/')[0] if rb else ''
                if not link and cpt:
                    if args.taxonomy.endswith('category'):
                        link = base + '/wp-json/geodir/v2/' + cpt + '/categories'
                    elif args.taxonomy.endswith('_tags') or args.taxonomy.endswith('tags'):
                        link = base + '/wp-json/geodir/v2/' + cpt + '/tags'
                if not link:
                    print('Fetch terms failed', 404)
                else:
                    code_terms, terms_json = http_get(link + ('&per_page=100' if '?' in link else '?per_page=100'))
                    if code_terms == 200:
                        try:
                            arr = json.loads(terms_json)
                        except Exception:
                            arr = []
                        items = []
                        for term in arr:
                            items.append({
                                'id': str(term.get('id')),
                                'slug': term.get('slug', ''),
                                'name': term.get('name', ''),
                                'parent': term.get('parent', 0)
                            })
                        print(json.dumps({'terms': items}, indent=2))
                    else:
                        if cpt:
                            alt = ''
                            if args.taxonomy.endswith('category'):
                                alt = base + '/wp-json/geodir/v2/' + cpt + '/categories?per_page=100'
                            elif args.taxonomy.endswith('_tags') or args.taxonomy.endswith('tags'):
                                alt = base + '/wp-json/geodir/v2/' + cpt + '/tags?per_page=100'
                            if alt:
                                code_terms2, terms_json2 = http_get(alt)
                                if code_terms2 == 200:
                                    try:
                                        arr = json.loads(terms_json2)
                                    except Exception:
                                        arr = []
                                    items = []
                                    for term in arr:
                                        items.append({
                                            'id': str(term.get('id')),
                                            'slug': term.get('slug', ''),
                                            'name': term.get('name', ''),
                                            'parent': term.get('parent', 0)
                                        })
                                    print(json.dumps({'terms': items}, indent=2))
                                else:
                                    print('Fetch terms failed', code_terms2)
                        else:
                            print('Fetch terms failed', code_terms)
            else:
                print('Fetch terms failed', code_t)

    if content:
        payload = {'title': args.title, 'content': content, 'status': 'publish' if args.publish else args.status}
        code_create, data_create = http_json(base + '/wp-json/wp/v2/pages', 'POST', headers, payload)
        if code_create >= 300:
            print('Create failed', code_create, json.dumps(data_create))
            return
        pid = data_create.get('id')
        link = data_create.get('link')
        print('Page created', pid, link)

        time.sleep(2)
        code_view, html = http_get(link)
        print('View code', code_view)
        markers = {'geodir': ('geodir' in html), 'gd_listings': ('gd_listings' in html or '[gd_listings' in html), 'carousel': ('gd-carousel' in html or 'carousel' in html)}
        print('Markers', json.dumps(markers))

        if args.screenshot:
            brs = [
                r'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
                r'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
                r'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
                r'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
            ]
            chosen = ''
            for pth in brs:
                if os.path.exists(pth):
                    chosen = pth
                    break
            if not chosen:
                print('Screenshot failed', 'browser_not_found')
            else:
                out = os.path.abspath(args.screenshot_out)
                try:
                    subprocess.run([chosen, '--headless', '--disable-gpu', '--window-size=1280,800', '--screenshot=' + out, link], check=False)
                    if os.path.exists(out):
                        print(json.dumps({'screenshot': out}, indent=2))
                    else:
                        print('Screenshot failed', 'no_file')
                except Exception as e:
                    print('Screenshot failed', str(e))

    if args.screenshot_url:
        url = args.screenshot_url
        brs = [
            r'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
            r'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
            r'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
            r'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
        ]
        chosen = ''
        for pth in brs:
            if os.path.exists(pth):
                chosen = pth
                break
        if not chosen:
            print('Screenshot failed', 'browser_not_found')
        else:
            out = os.path.abspath(args.screenshot_out)
            try:
                subprocess.run([chosen, '--headless', '--disable-gpu', '--window-size=1280,800', '--screenshot=' + out, url], check=False)
                if os.path.exists(out):
                    print(json.dumps({'screenshot': out}, indent=2))
                else:
                    print('Screenshot failed', 'no_file')
            except Exception as e:
                print('Screenshot failed', str(e))

if __name__ == '__main__':
    main()