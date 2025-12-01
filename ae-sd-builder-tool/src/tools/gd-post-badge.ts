import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { BADGE_KEYS, BADGE_CONDITIONS, validateBadgeOptions, generateShortcode } from "../utils/badge-validator.js";

export const gdPostBadgeTool: Tool = {
    name: "build_gd_post_badge",
    description: "Builds a GeoDirectory Post Badge shortcode based on key, condition, and value.",
    inputSchema: {
        type: "object",
        properties: {
            key: {
                type: "string",
                enum: Object.keys(BADGE_KEYS),
                description: "The field or attribute to check for the badge.",
            },
            condition: {
                type: "string",
                enum: Object.keys(BADGE_CONDITIONS),
                description: "The logical condition to apply.",
            },
            value: {
                type: "string",
                description: "The value to compare against (maps to 'search' parameter).",
            },
        },
        required: ["key"],
    },
};

export async function handleGdPostBadge(args: any) {
    try {
        const options = validateBadgeOptions(args);
        const shortcode = generateShortcode(options);

        return {
            content: [
                {
                    type: "text",
                    text: shortcode,
                },
            ],
        };
    } catch (error: any) {
        return {
            isError: true,
            content: [
                {
                    type: "text",
                    text: `Error building badge: ${error.message}`,
                },
            ],
        };
    }
}
