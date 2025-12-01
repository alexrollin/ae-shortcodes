# Project Context: GD Post Badge MCP Tool (Presets Only)

## Overview
This tool is a "Presets Only" generator for GeoDirectory Post Badges. It provides a comprehensive, scrollable library of pre-configured, full-color HTML badges. Users can browse categories, filter by type, and toggle between "Compact" and "Normal" views to see detailed configuration specs.

## Integration Context
*   **Navigation**: Accessed via `Make -> GD -> Badge` in the application menu.
*   **Interaction**: When a user copies a badge, the tool sends an `ack` signal to the MCP server to log the usage.

## UI Design (Material Design 3.0)
*   **Theme**: Lavender/Violet (`#EADDFF`, `#6750A4`).
*   **Layout**:
    *   **Header**: Title, Category Filter (Chips), View Toggle (Compact/Normal).
    *   **Scrollable Area**: A responsive grid/list of badge cards.
    *   **Sticky Footer**: A "Copy All Blocks" button always visible at the bottom.
*   **Badge Card (Compact View)**:
    *   **Visual**: Full-color HTML preview.
    *   **Info**: "i" icon (White bg, Grey outline/text). Hovering shows a simple tooltip.
    *   **Actions**: Copy Shortcode, Copy Block.
*   **Badge Card (Normal View)**:
    *   **Visual**: Full-color HTML preview.
    *   **Details**: Expanded text block showing `Key`, `Condition`, `Value`, `Icon`, `Colors`, `Classes`.
    *   **Actions**: Copy Shortcode, Copy Block.

## Logging Specification ('Ack' Signal)
```json
{
  "event": "tool_usage",
  "tool": "gd_post_badge",
  "action": "copy",
  "target": "shortcode" | "block" | "all",
  "badge_id": "preset_id",
  "timestamp": "ISO_8601_STRING"
}
```

## Badge Library Specifications

### Claim Listing
1.  **Claimed**: `{"key": "is_claimed", "condition": "is_not_empty", "badge": "Claimed", "bg_color": "#28a745", "icon": "fas fa-check"}`
2.  **Verified**: `{"key": "is_claimed", "condition": "is_not_empty", "badge": "Verified", "bg_color": "#0073aa", "icon": "fas fa-shield-alt"}`

### Core Status
3.  **Featured**: `{"key": "featured", "condition": "is_equal", "value": "1", "badge": "Featured", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-star"}`
4.  **New**: `{"key": "post_date", "condition": "is_less_than", "search": "+30", "badge": "New", "bg_color": "#0073aa", "icon": "fas fa-certificate"}`
5.  **Updated**: `{"key": "post_modified", "condition": "is_less_than", "search": "+30", "badge": "Updated", "bg_color": "#ff8040", "icon": "fas fa-sync"}`
6.  **Hot**: `{"key": "post_views", "condition": "is_greater_than", "search": "1000", "badge": "Hot", "bg_color": "#dc3545", "icon": "fas fa-fire"}`
7.  **Top Rated**: `{"key": "rating", "condition": "is_greater_than", "search": "4.5", "badge": "Top Rated", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-trophy"}`
8.  **Open**: `{"key": "business_hours", "condition": "is_open", "badge": "Open", "bg_color": "#28a745", "icon": "fas fa-door-open"}`
9.  **Closed**: `{"key": "business_hours", "condition": "is_closed", "badge": "Closed", "bg_color": "#dc3545", "icon": "fas fa-door-closed"}`

### Accommodation Features
10. **WiFi**: `{"key": "wifi", "condition": "is_not_empty", "badge": "Free WiFi", "bg_color": "#6c757d", "icon": "fas fa-wifi"}`
11. **Pool**: `{"key": "pool", "condition": "is_not_empty", "badge": "Pool", "bg_color": "#0073aa", "icon": "fas fa-swimming-pool"}`
12. **AC**: `{"key": "air_conditioning", "condition": "is_not_empty", "badge": "A/C", "bg_color": "#6c757d", "icon": "fas fa-snowflake"}`
13. **Parking**: `{"key": "parking", "condition": "is_not_empty", "badge": "Parking", "bg_color": "#6c757d", "icon": "fas fa-parking"}`
14. **Gym**: `{"key": "gym", "condition": "is_not_empty", "badge": "Gym", "bg_color": "#6c757d", "icon": "fas fa-dumbbell"}`
15. **Spa**: `{"key": "spa", "condition": "is_not_empty", "badge": "Spa", "bg_color": "#e83e8c", "icon": "fas fa-spa"}`
16. **Breakfast**: `{"key": "breakfast", "condition": "is_not_empty", "badge": "Breakfast", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-coffee"}`
17. **Pet Friendly**: `{"key": "pets_allowed", "condition": "is_not_empty", "badge": "Pets OK", "bg_color": "#28a745", "icon": "fas fa-paw"}`
18. **Accessible**: `{"key": "wheelchair_accessible", "condition": "is_not_empty", "badge": "Accessible", "bg_color": "#0073aa", "icon": "fas fa-wheelchair"}`
19. **Kitchen**: `{"key": "kitchen", "condition": "is_not_empty", "badge": "Kitchen", "bg_color": "#6c757d", "icon": "fas fa-utensils"}`

### Special Offers (Key: special_offers)
20. **Discount**: `{"key": "special_offers", "condition": "is_contains", "search": "discount", "badge": "Discount", "bg_color": "#dc3545", "icon": "fas fa-percent"}`
21. **Sale**: `{"key": "special_offers", "condition": "is_contains", "search": "sale", "badge": "Sale", "bg_color": "#dc3545", "icon": "fas fa-tags"}`
22. **Coupon**: `{"key": "special_offers", "condition": "is_contains", "search": "coupon", "badge": "Coupon", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-cut"}`
23. **Free Trial**: `{"key": "special_offers", "condition": "is_contains", "search": "trial", "badge": "Free Trial", "bg_color": "#28a745", "icon": "fas fa-gift"}`
24. **Gift Cards**: `{"key": "special_offers", "condition": "is_contains", "search": "gift_card", "badge": "Gift Cards", "bg_color": "#6f42c1", "icon": "fas fa-credit-card"}`

### Social & Contact
25. **WhatsApp**: `{"key": "phone", "condition": "is_not_empty", "badge": "WhatsApp", "bg_color": "#25D366", "icon": "fab fa-whatsapp", "link": "https://wa.me/%%input%%"}`
26. **Website**: `{"key": "website", "condition": "is_not_empty", "badge": "Website", "bg_color": "#0073aa", "icon": "fas fa-globe", "link": "%%input%%"}`
27. **Call Now**: `{"key": "phone", "condition": "is_not_empty", "badge": "Call Now", "bg_color": "#28a745", "icon": "fas fa-phone", "link": "tel:%%input%%"}`
28. **Email**: `{"key": "email", "condition": "is_not_empty", "badge": "Email", "bg_color": "#6c757d", "icon": "fas fa-envelope", "link": "mailto:%%input%%"}`
29. **Facebook**: `{"key": "facebook", "condition": "is_not_empty", "badge": "Facebook", "bg_color": "#1877F2", "icon": "fab fa-facebook-f", "link": "%%input%%"}`
30. **Instagram**: `{"key": "instagram", "condition": "is_not_empty", "badge": "Instagram", "bg_color": "#E4405F", "icon": "fab fa-instagram", "link": "%%input%%"}`
31. **X (Twitter)**: `{"key": "twitter", "condition": "is_not_empty", "badge": "X", "bg_color": "#000000", "icon": "fab fa-x-twitter", "link": "%%input%%"}`
32. **YouTube**: `{"key": "youtube", "condition": "is_not_empty", "badge": "YouTube", "bg_color": "#FF0000", "icon": "fab fa-youtube", "link": "%%input%%"}`

### Content & Media
33. **Play Video**: `{"key": "video", "condition": "is_not_empty", "badge": "Play Video", "bg_color": "#dc3545", "icon": "fas fa-play", "class": "bs-util-video-popup"}`
34. **360 Tour**: `{"key": "360_tour", "condition": "is_not_empty", "badge": "360 Tour", "bg_color": "#17a2b8", "icon": "fas fa-vr-cardboard"}`
# Project Context: GD Post Badge MCP Tool (Presets Only)

## Overview
This tool is a "Presets Only" generator for GeoDirectory Post Badges. It provides a comprehensive, scrollable library of pre-configured, full-color HTML badges. Users can browse categories, filter by type, and toggle between "Compact" and "Normal" views to see detailed configuration specs.

## Integration Context
*   **Navigation**: Accessed via `Make -> GD -> Badge` in the application menu.
*   **Interaction**: When a user copies a badge, the tool sends an `ack` signal to the MCP server to log the usage.

## UI Design (Material Design 3.0)
*   **Theme**: Lavender/Violet (`#EADDFF`, `#6750A4`).
*   **Layout**:
    *   **Header**: Title, Category Filter (Chips), View Toggle (Compact/Normal).
    *   **Scrollable Area**: A responsive grid/list of badge cards.
    *   **Sticky Footer**: A "Copy All Blocks" button always visible at the bottom.
*   **Badge Card (Compact View)**:
    *   **Visual**: Full-color HTML preview.
    *   **Info**: "i" icon (White bg, Grey outline/text). Hovering shows a simple tooltip.
    *   **Actions**: Copy Shortcode, Copy Block.
*   **Badge Card (Normal View)**:
    *   **Visual**: Full-color HTML preview.
    *   **Details**: Expanded text block showing `Key`, `Condition`, `Value`, `Icon`, `Colors`, `Classes`.
    *   **Actions**: Copy Shortcode, Copy Block.

## Logging Specification ('Ack' Signal)
```json
{
  "event": "tool_usage",
  "tool": "gd_post_badge",
  "action": "copy",
  "target": "shortcode" | "block" | "all",
  "badge_id": "preset_id",
  "timestamp": "ISO_8601_STRING"
}
```

## Badge Library Specifications

### Claim Listing
1.  **Claimed**: `{"key": "is_claimed", "condition": "is_not_empty", "badge": "Claimed", "bg_color": "#28a745", "icon": "fas fa-check"}`
2.  **Verified**: `{"key": "is_claimed", "condition": "is_not_empty", "badge": "Verified", "bg_color": "#0073aa", "icon": "fas fa-shield-alt"}`

### Core Status
3.  **Featured**: `{"key": "featured", "condition": "is_equal", "value": "1", "badge": "Featured", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-star"}`
4.  **New**: `{"key": "post_date", "condition": "is_less_than", "search": "+30", "badge": "New", "bg_color": "#0073aa", "icon": "fas fa-certificate"}`
5.  **Updated**: `{"key": "post_modified", "condition": "is_less_than", "search": "+30", "badge": "Updated", "bg_color": "#ff8040", "icon": "fas fa-sync"}`
6.  **Hot**: `{"key": "post_views", "condition": "is_greater_than", "search": "1000", "badge": "Hot", "bg_color": "#dc3545", "icon": "fas fa-fire"}`
7.  **Top Rated**: `{"key": "rating", "condition": "is_greater_than", "search": "4.5", "badge": "Top Rated", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-trophy"}`
8.  **Open**: `{"key": "business_hours", "condition": "is_open", "badge": "Open", "bg_color": "#28a745", "icon": "fas fa-door-open"}`
9.  **Closed**: `{"key": "business_hours", "condition": "is_closed", "badge": "Closed", "bg_color": "#dc3545", "icon": "fas fa-door-closed"}`

### Accommodation Features
10. **WiFi**: `{"key": "wifi", "condition": "is_not_empty", "badge": "Free WiFi", "bg_color": "#6c757d", "icon": "fas fa-wifi"}`
11. **Pool**: `{"key": "pool", "condition": "is_not_empty", "badge": "Pool", "bg_color": "#0073aa", "icon": "fas fa-swimming-pool"}`
12. **AC**: `{"key": "air_conditioning", "condition": "is_not_empty", "badge": "A/C", "bg_color": "#6c757d", "icon": "fas fa-snowflake"}`
13. **Parking**: `{"key": "parking", "condition": "is_not_empty", "badge": "Parking", "bg_color": "#6c757d", "icon": "fas fa-parking"}`
14. **Gym**: `{"key": "gym", "condition": "is_not_empty", "badge": "Gym", "bg_color": "#6c757d", "icon": "fas fa-dumbbell"}`
15. **Spa**: `{"key": "spa", "condition": "is_not_empty", "badge": "Spa", "bg_color": "#e83e8c", "icon": "fas fa-spa"}`
16. **Breakfast**: `{"key": "breakfast", "condition": "is_not_empty", "badge": "Breakfast", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-coffee"}`
17. **Pet Friendly**: `{"key": "pets_allowed", "condition": "is_not_empty", "badge": "Pets OK", "bg_color": "#28a745", "icon": "fas fa-paw"}`
18. **Accessible**: `{"key": "wheelchair_accessible", "condition": "is_not_empty", "badge": "Accessible", "bg_color": "#0073aa", "icon": "fas fa-wheelchair"}`
19. **Kitchen**: `{"key": "kitchen", "condition": "is_not_empty", "badge": "Kitchen", "bg_color": "#6c757d", "icon": "fas fa-utensils"}`

### Special Offers (Key: special_offers)
20. **Discount**: `{"key": "special_offers", "condition": "is_contains", "search": "discount", "badge": "Discount", "bg_color": "#dc3545", "icon": "fas fa-percent"}`
21. **Sale**: `{"key": "special_offers", "condition": "is_contains", "search": "sale", "badge": "Sale", "bg_color": "#dc3545", "icon": "fas fa-tags"}`
22. **Coupon**: `{"key": "special_offers", "condition": "is_contains", "search": "coupon", "badge": "Coupon", "bg_color": "#ffc107", "txt_color": "#000", "icon": "fas fa-cut"}`
23. **Free Trial**: `{"key": "special_offers", "condition": "is_contains", "search": "trial", "badge": "Free Trial", "bg_color": "#28a745", "icon": "fas fa-gift"}`
24. **Gift Cards**: `{"key": "special_offers", "condition": "is_contains", "search": "gift_card", "badge": "Gift Cards", "bg_color": "#6f42c1", "icon": "fas fa-credit-card"}`

### Social & Contact
25. **WhatsApp**: `{"key": "phone", "condition": "is_not_empty", "badge": "WhatsApp", "bg_color": "#25D366", "icon": "fab fa-whatsapp", "link": "https://wa.me/%%input%%"}`
26. **Website**: `{"key": "website", "condition": "is_not_empty", "badge": "Website", "bg_color": "#0073aa", "icon": "fas fa-globe", "link": "%%input%%"}`
27. **Call Now**: `{"key": "phone", "condition": "is_not_empty", "badge": "Call Now", "bg_color": "#28a745", "icon": "fas fa-phone", "link": "tel:%%input%%"}`
28. **Email**: `{"key": "email", "condition": "is_not_empty", "badge": "Email", "bg_color": "#6c757d", "icon": "fas fa-envelope", "link": "mailto:%%input%%"}`
29. **Facebook**: `{"key": "facebook", "condition": "is_not_empty", "badge": "Facebook", "bg_color": "#1877F2", "icon": "fab fa-facebook-f", "link": "%%input%%"}`
30. **Instagram**: `{"key": "instagram", "condition": "is_not_empty", "badge": "Instagram", "bg_color": "#E4405F", "icon": "fab fa-instagram", "link": "%%input%%"}`
31. **X (Twitter)**: `{"key": "twitter", "condition": "is_not_empty", "badge": "X", "bg_color": "#000000", "icon": "fab fa-x-twitter", "link": "%%input%%"}`
32. **YouTube**: `{"key": "youtube", "condition": "is_not_empty", "badge": "YouTube", "bg_color": "#FF0000", "icon": "fab fa-youtube", "link": "%%input%%"}`

### Content & Media
33. **Play Video**: `{"key": "video", "condition": "is_not_empty", "badge": "Play Video", "bg_color": "#dc3545", "icon": "fas fa-play", "class": "bs-util-video-popup"}`
34. **360 Tour**: `{"key": "360_tour", "condition": "is_not_empty", "badge": "360 Tour", "bg_color": "#17a2b8", "icon": "fas fa-vr-cardboard"}`
35. **Gallery**: `{"key": "gallery", "condition": "is_not_empty", "badge": "Photos", "bg_color": "#6c757d", "icon": "fas fa-images"}`

## Technical Implementation
*   **Mockup**: HTML/CSS/JS file (`mockup_badge_tool.html`).
*   **Data Structure**: Badges defined as a JSON array in the script for easy generation.
*   **View Toggle**: Switch between "Compact" (Grid) and "Normal" (List with details).
