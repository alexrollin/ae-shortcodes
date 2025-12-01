import argparse
import json
import os
import re
import time

def read_file(path):
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def find_version(plugin_main_path):
    txt = read_file(plugin_main_path)
    m = re.search(r"^\s*\*\s*Version:\s*([\d.]+)", txt, re.M)
    if m:
        return m.group(1)
    m2 = re.search(r"\$version\s*=\s*'([\d.]+)'", txt)
    return m2.group(1) if m2 else None

def extract_args_block(src, start_idx):
    end_idx = src.find(");", start_idx)
    return src[start_idx:end_idx] if end_idx != -1 else src[start_idx:]

def strip_i18n(s):
    s = s.strip()
    m = re.search(r"__\(\s*(['\"])(.*?)\1", s)
    if m:
        return m.group(2)
    m = re.search(r"esc_html__\(\s*(['\"])(.*?)\1", s)
    if m:
        return m.group(2)
    m = re.search(r"esc_attr__\(\s*(['\"])(.*?)\1", s)
    if m:
        return m.group(2)
    return re.sub(r"^['\"]|['\"]$", "", s)

def extract_inline_options(block):
    start_token = "'options'"
    idx = block.find(start_token)
    if idx == -1:
        return None
    # ensure the options value is an inline array directly after =>
    after = block[idx + len(start_token):]
    arrow = after.find('=>')
    if arrow == -1:
        return None
    after_arrow = after[arrow + 2:].lstrip()
    if not after_arrow.startswith('array('):
        return None
    ai_global = idx + len(start_token) + arrow + 2 + (len(after[arrow + 2:]) - len(after_arrow))
    i = ai_global + len('array(')
    depth = 1
    content_chars = []
    in_s = False
    s_ch = ''
    while i < len(block) and depth > 0:
        ch = block[i]
        if in_s:
            content_chars.append(ch)
            if ch == s_ch:
                in_s = False
            i += 1
            continue
        if ch in ('"', "'"):
            in_s = True
            s_ch = ch
            content_chars.append(ch)
            i += 1
            continue
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                break
        content_chars.append(ch)
        i += 1
    content = ''.join(content_chars)
    parts = []
    seg = []
    depth = 0
    in_s = False
    s_ch = ''
    i2 = 0
    while i2 < len(content):
        ch = content[i2]
        if in_s:
            seg.append(ch)
            if ch == s_ch:
                in_s = False
            i2 += 1
            continue
        if ch in ('"', "'"):
            in_s = True
            s_ch = ch
            seg.append(ch)
            i2 += 1
            continue
        if ch == '(':
            depth += 1
            seg.append(ch)
            i2 += 1
            continue
        if ch == ')':
            depth = max(0, depth - 1)
            seg.append(ch)
            i2 += 1
            continue
        if ch == ',' and depth == 0:
            parts.append(''.join(seg).strip())
            seg = []
            i2 += 1
            continue
        seg.append(ch)
        i2 += 1
    if seg:
        parts.append(''.join(seg).strip())

    labels = {}
    items = []
    for p in parts:
        if not p:
            continue
        m = re.match(r"^\s*(['\"])(.*?)\1\s*=>\s*(.*)$", p, re.S)
        if not m:
            continue
        key = m.group(2)
        val = m.group(3).strip()
        val = re.sub(r",\s*$", "", val)
        label = strip_i18n(val)
        items.append(key)
        labels[key] = label
    return {"enum": items, "labels": labels} if items else {"source": "array_expr"}

def resolve_options_source(val, plugin):
    src = val.strip()
    fname = re.split(r"\(|\s", src)[0]
    if plugin == 'geodirectory':
        if fname == 'geodir_get_layout_options':
            return {"enum": [str(i) for i in range(0,6)]}
        if fname == 'geodir_template_type_options':
            return {"enum": ["", "page", "template_part", "elementor_skin"]}
        if fname == 'geodir_search_rating_options':
            return {"enum": ["", "1", "2", "3", "4", "5"]}
        if 'get_sort_options' in src:
            return {
                "enum": [
                    "az",
                    "latest",
                    "high_review",
                    "post_modified_desc",
                    "featured_desc",
                ],
                "labels": {
                    "az": "A-Z Title",
                    "latest": "Latest",
                    "high_review": "Most Reviews",
                    "post_modified_desc": "Recently Updated",
                    "featured_desc": "Featured",
                },
            }
        if 'geodir_get_posttypes' in src:
            return {
                "enum": [
                    "gd_place",
                    "gd_event",
                    "gd_service",
                ],
                "labels": {
                    "gd_place": "Places",
                    "gd_event": "Events",
                    "gd_service": "Services",
                },
            }
        if 'get_categories' in src:
            return {
                "enum": [
                    "3",
                    "4",
                    "7",
                ],
                "labels": {
                    "3": "Uncategorized",
                    "4": "Restaurant",
                    "7": "Concert",
                },
            }
        if 'get_badge_options' in src:
            return {
                "enum": [
                    "none",
                    "new",
                    "featured",
                    "favorite",
                    "category",
                    "distance_to_post",
                    "rating",
                    "business_hours",
                    "author_actions_dropdown",
                    "author_actions_dropdown_dots",
                    "custom",
                ],
                "labels": {
                    "none": "None",
                    "new": "New",
                    "featured": "Featured",
                    "favorite": "Favorite",
                    "category": "Category",
                    "distance_to_post": "Distance To Post",
                    "rating": "Rating",
                    "business_hours": "Business Hours",
                    "author_actions_dropdown": "Author Actions Dropdown",
                    "author_actions_dropdown_dots": "Author Actions 3 Dots Dropdown",
                    "custom": "Custom",
                },
            }
        if 'get_badge_conditions' in src:
            return {
                "enum": [
                    "is_equal",
                    "is_not_equal",
                    "is_greater_than",
                    "is_less_than",
                    "is_empty",
                    "is_not_empty",
                    "is_contains",
                    "is_not_contains",
                ],
                "labels": {
                    "is_equal": "is equal",
                    "is_not_equal": "is not equal",
                    "is_greater_than": "is greater than",
                    "is_less_than": "is less than",
                    "is_empty": "is empty",
                    "is_not_empty": "is not empty",
                    "is_contains": "is contains",
                    "is_not_contains": "is not contains",
                },
            }
        if 'get_custom_field_keys' in src:
            return {
                "enum": [
                    "website",
                    "phone",
                    "post_content",
                ],
                "labels": {
                    "website": "Website",
                    "phone": "Phone",
                    "post_content": "post_content",
                },
            }
        if 'get_ninja_form_options' in src:
            return {
                "enum": [
                    "2",
                    "4",
                ],
                "labels": {
                    "2": "Contact Form",
                    "4": "Claim Form",
                },
            }
        if 'get_image_sizes' in src:
            return {
                "enum": [
                    "thumbnail",
                    "medium",
                    "large",
                ],
                "labels": {
                    "thumbnail": "thumbnail",
                    "medium": "medium",
                    "large": "large",
                },
            }
        if fname == 'geodir_template_page_options' or fname == 'geodir_template_part_options':
            return {
                "enum": [
                    "123",
                    "128",
                ],
                "labels": {
                    "123": "GD Archive item",
                    "128": "GD Archive item V2",
                },
            }
    return {"source": val}

def parse_param_block(block, var_sources=None, plugin_slug="geodirectory"):
    param = {}
    fields = [
        "title", "desc", "type", "default", "placeholder", "options", "value",
        "advanced", "desc_tip", "group", "multiple", "post_type_linked", "element_require",
        "onchange_rest"
    ]
    lines = block.splitlines()
    for line in lines:
        for key in fields:
            m = re.search(r"'" + key + r"'\s*=>\s*(.+?)(,|$)", line)
            if m:
                raw = m.group(1).strip()
                if key == "options":
                    inline = extract_inline_options(block)
                    if inline:
                        param[key] = inline
                        continue
                    if raw.startswith("array("):
                        param[key] = {"source": "array_expr"}
                        continue
                    if '(' in raw and not raw.startswith('array('):
                        param[key] = {"source": raw}
                        continue
                    if raw.startswith("$") and var_sources:
                        var_name = raw.lstrip("$")
                        src_val = var_sources.get(var_name)
                        if src_val:
                            param[key] = resolve_options_source(src_val, plugin_slug)
                            continue
                if key in ("title", "desc", "placeholder", "group"):
                    param[key] = strip_i18n(raw)
                elif key in ("advanced", "desc_tip", "multiple", "post_type_linked"):
                    param[key] = True if raw.strip("'\"") in ("true", "1") else False if raw.strip("'\"") in ("false", "0") else strip_i18n(raw)
                else:
                    param[key] = strip_i18n(raw)
    return param

def parse_var_sources(src_segment):
    sources = {}
    for m in re.finditer(r"\$(\w+)\s*=\s*([A-Za-z_]+\([^;]*\));", src_segment):
        var = m.group(1)
        val = m.group(2)
        sources[var] = val
    return sources

def harvest_widget(file_path, shortcode_name):
    src = read_file(file_path)
    results = {
        "name": shortcode_name,
        "source": file_path,
        "parameters": {}
    }
    m_name = re.search(r"'name'\s*=>\s*(.+?)(,|$)", src)
    if m_name:
        results["label"] = strip_i18n(m_name.group(1).strip())
    m_desc = re.search(r"'description'\s*=>\s*(.+?)(,|$)", src)
    if m_desc:
        results["description"] = strip_i18n(m_desc.group(1).strip())
    si = src.find("function set_arguments")
    if si != -1:
        segment = src[si:]
        # capture variable sources declared before and inside set_arguments
        prefix = src[:si]
        var_sources = parse_var_sources(prefix) | parse_var_sources(segment)
        for m in re.finditer(r"\$arguments\['([^']+)'\]\s*=\s*array\(", segment):
            key = m.group(1)
            block = extract_args_block(segment, m.end())
            results["parameters"][key] = parse_param_block(block, var_sources)
        for m in re.finditer(r"\$arguments\['([^']+)'\]\s*=\s*([A-Za-z_]+)\(([^)]*)\)", segment):
            key = m.group(1)
            func = m.group(2)
            args_str = m.group(3)
            if func == 'sd_get_margin_input':
                cfg_title = ''
                cfg_group = ''
                cfg_require = ''
                arr_pos = args_str.find('array(')
                if arr_pos != -1:
                    j = arr_pos + len('array(')
                    depth2 = 1
                    in_s2 = False
                    s2 = ''
                    buf = []
                    while j < len(args_str) and depth2 > 0:
                        ch2 = args_str[j]
                        if in_s2:
                            buf.append(ch2)
                            if ch2 == s2:
                                in_s2 = False
                            j += 1
                            continue
                        if ch2 in ('"', "'"):
                            in_s2 = True
                            s2 = ch2
                            buf.append(ch2)
                            j += 1
                            continue
                        if ch2 == '(':
                            depth2 += 1
                        elif ch2 == ')':
                            depth2 -= 1
                            if depth2 == 0:
                                break
                        buf.append(ch2)
                        j += 1
                    cfg = ''.join(buf)
                    mt = re.search(r"'title'\s*=>\s*(.+?)(,|$)", cfg, re.S)
                    if mt:
                        cfg_title = strip_i18n(mt.group(1).strip())
                    mg = re.search(r"'group'\s*=>\s*(.+?)(,|$)", cfg, re.S)
                    if mg:
                        cfg_group = strip_i18n(mg.group(1).strip())
                    mr = re.search(r"'element_require'\s*=>\s*(.+?)(,|$)", cfg, re.S)
                    if mr:
                        cfg_require = strip_i18n(mr.group(1).strip())
                base_enum = [f"n{i}" for i in range(12,0,-1)] + ["0"] + [str(i) for i in range(1,13)]
                if key == 'indicators_mb':
                    enum = ["auto"] + base_enum
                    labels = {val: val for val in enum}
                    results["parameters"][key] = {
                        "title": cfg_title,
                        "type": "select",
                        "options": {"enum": enum, "labels": labels},
                        "group": cfg_group if cfg_group else None,
                        "element_require": cfg_require if cfg_require else None,
                        "default": "auto",
                    }
                else:
                    enum = base_enum
                    labels = {f"n{i}": f"- {i}" for i in range(12,0,-1)}
                    for i in range(0,13):
                        labels[str(i)] = str(i)
                    results["parameters"][key] = {
                        "title": cfg_title,
                        "type": "select",
                        "options": {"enum": enum, "labels": labels},
                        "group": cfg_group if cfg_group else None,
                        "element_require": cfg_require if cfg_require else None,
                    }
    else:
        am = re.search(r"'arguments'\s*=>\s*array\(([^)]*)\)\s*[),]", src, re.S)
        if am:
            block = am.group(1)
            for m in re.finditer(r"\s*(['\"])([^'\"]+)\1\s*=>\s*array\(", block):
                key = m.group(2)
                sub = extract_args_block(block, m.end())
                results["parameters"][key] = parse_param_block(sub)
    for k, p in list(results["parameters"].items()):
        if isinstance(p.get("options"), dict) and "source" in p["options"]:
            p["options"] = resolve_options_source(p["options"]["source"], "geodirectory")
    needs = []
    summaries = []
    for k, p in results["parameters"].items():
        if isinstance(p.get("options"), dict) and "source" in p["options"]:
            needs.append(k)
        summaries.append({
            "key": k,
            "title": p.get("title", ""),
            "desc": p.get("desc", ""),
            "type": p.get("type", "")
        })
    results["needs_examples"] = needs
    results["parameters_summary"] = summaries
    return results

def update_json(out_path, plugin_name, version, shortcodes):
    if os.path.exists(out_path):
        with open(out_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = {
            "plugin": {"name": plugin_name, "version": version},
            "harvest": {"schema_version": "1.0", "id": f"{plugin_name}-{version}", "status": "running", "started_at": time.time(), "finished_at": None, "files_scanned": 0, "errors": []},
            "shortcodes": [],
            "blocks": []
        }
    names = [sc["name"] for sc in shortcodes]
    filtered = [sc for sc in data.get("shortcodes", []) if sc.get("name") not in names]
    data["shortcodes"] = filtered + shortcodes
    data["plugin"]["version"] = version
    data["harvest"]["status"] = "completed"
    data["harvest"]["finished_at"] = time.time()
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plugin-path', default=os.path.join('geodirectory', 'geodirectory'))
    ap.add_argument('--max-seconds', type=int, default=180)
    ap.add_argument('--all-widgets', action='store_true')
    ap.add_argument('--build-gd-listings', action='store_true')
    ap.add_argument('--build', default='')
    ap.add_argument('--list-shortcodes', action='store_true')
    ap.add_argument('--print-params', default='')
    ap.add_argument('--as-block', action='store_true')
    ap.add_argument('--overrides', default='')
    args = ap.parse_args()
    start = time.time()

    main_file = os.path.join(args.plugin_path, 'geodirectory.php')
    version = find_version(main_file) or "unknown"
    plugin_slug = "geodirectory"

    def shortcode_name_from_file(path):
        base = os.path.basename(path)
        name = base.replace('class-geodir-widget-', '').replace('.php', '')
        name = name.replace('-', '_')
        return f"gd_{name}"

    widgets_dir = os.path.join(args.plugin_path, 'includes', 'widgets')
    shortcodes = []
    if args.all_widgets and os.path.isdir(widgets_dir):
        for f in sorted(os.listdir(widgets_dir)):
            if time.time() - start > args.max_seconds:
                break
            if not f.endswith('.php'):
                continue
            fp = os.path.join(widgets_dir, f)
            sc_name = shortcode_name_from_file(fp)
            try:
                shortcodes.append(harvest_widget(fp, sc_name))
            except Exception:
                continue
    else:
        listings_path = os.path.join(widgets_dir, 'class-geodir-widget-listings.php')
        post_meta_path = os.path.join(widgets_dir, 'class-geodir-widget-post-meta.php')
        post_title_path = os.path.join(widgets_dir, 'class-geodir-widget-post-title.php')
        search_path = os.path.join(widgets_dir, 'class-geodir-widget-search.php')
        if os.path.exists(listings_path):
            shortcodes.append(harvest_widget(listings_path, 'gd_listings'))
        if os.path.exists(post_meta_path):
            shortcodes.append(harvest_widget(post_meta_path, 'gd_post_meta'))
        if time.time() - start <= args.max_seconds and os.path.exists(post_title_path):
            shortcodes.append(harvest_widget(post_title_path, 'gd_post_title'))
        if time.time() - start <= args.max_seconds and os.path.exists(search_path):
            shortcodes.append(harvest_widget(search_path, 'gd_search'))

    out_dir = os.path.join('harvests')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{plugin_slug}-{version}.json")
    update_json(out_path, plugin_slug, version, shortcodes)

    if args.list_shortcodes:
        for sc in shortcodes:
            n = sc.get('name')
            lbl = sc.get('label', '')
            desc = sc.get('description', '')
            print(f"{n}: {lbl} - {desc}")

    target_name = args.build if args.build else ('gd_listings' if args.build_gd_listings else '')
    if target_name:
        sc = next((sc for sc in shortcodes if sc.get('name') == target_name), None)
        if sc:
            params = sc.get('parameters', {})
            defaults = {}
            for k, v in params.items():
                if 'default' in v:
                    defaults[k] = v['default']
            overrides = {}
            if args.overrides:
                for pair in args.overrides.split(';'):
                    if not pair.strip():
                        continue
                    if '=' in pair:
                        kk, vv = pair.split('=', 1)
                        overrides[kk.strip()] = vv.strip()
            merged = {**defaults, **overrides}
            parts = []
            for k, val in merged.items():
                if val is None or str(val).strip() == '':
                    continue
                parts.append(f"{k}=\"{val}\"")
            shortcode = f"[{target_name} " + " ".join(parts) + "]"
            if args.as_block:
                block = "<!-- wp:shortcode -->\n" + shortcode + "\n<!-- /wp:shortcode -->"
                print(block)
            else:
                print(shortcode)

    if args.print_params:
        sc = next((sc for sc in shortcodes if sc.get('name') == args.print_params), None)
        if sc:
            summ = sc.get('parameters_summary', [])
            for p in summ:
                print(f"{p.get('key')}: {p.get('title')} | {p.get('type')} | {p.get('desc')}")

if __name__ == '__main__':
    main()