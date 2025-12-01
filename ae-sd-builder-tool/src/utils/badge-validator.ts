export interface BadgeOptions {
    key: string;
    condition: string;
    value?: string; // Maps to 'search' parameter in shortcode
}

export const BADGE_KEYS = {
    none: "None",
    new: "New",
    featured: "Featured",
    favorite: "Favorite",
    category: "Category",
    default_category: "Default Category",
    distance_to_post: "Distance To Post",
    rating: "Rating",
    business_hours: "Business Hours",
    author_actions_dropdown: "Author Actions Dropdown",
    author_actions_dropdown_dots: "Author Actions 3 Dots Dropdown",
    custom: "Custom",
    claimed: "Claimed",
    post_modified: "Post Modified",
    post_date: "Post Date",
    phone: "Phone",
    website: "Website",
    post_title: "Post Title",
    post_tags: "Post Tags",
};

export const BADGE_CONDITIONS = {
    is_equal: "is equal",
    is_not_equal: "is not equal",
    is_greater_than: "is greater than",
    is_less_than: "is less than",
    is_empty: "is empty",
    is_not_empty: "is not empty",
    is_contains: "is contains",
    is_not_contains: "is not contains",
};

export function validateBadgeOptions(options: any): BadgeOptions {
    const { key, condition } = options;

    if (!key || !Object.keys(BADGE_KEYS).includes(key)) {
        throw new Error(`Invalid key: ${key}`);
    }

    if (condition && !Object.keys(BADGE_CONDITIONS).includes(condition)) {
        throw new Error(`Invalid condition: ${condition}`);
    }

    return {
        key,
        condition,
        value: options.value || "",
    };
}

export function generateShortcode(options: BadgeOptions): string {
    const { key, condition, value } = options;
    let shortcode = `[gd_post_badge key="${key}"`;

    if (condition) shortcode += ` condition="${condition}"`;
    // User specified that 'value' maps to 'search'
    if (value) shortcode += ` search="${value}"`;

    shortcode += "]";
    return shortcode;
}
