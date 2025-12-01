
const { handleGdPostBadge } = require('./dist/tools/gd-post-badge');

async function test() {
    console.log("Testing gd_post_badge tool (Simplified)...");

    const testCases = [
        {
            name: "Valid input (Basic)",
            args: { key: "featured", condition: "is_equal", value: "1" },
            expected: '[gd_post_badge key="featured" condition="is_equal" search="1"]'
        },
        {
            name: "Valid input (Preset: Recently Updated)",
            args: { key: "post_modified", condition: "is_less_than", value: "+30" },
            expected: '[gd_post_badge key="post_modified" condition="is_less_than" search="+30"]'
        },
        {
            name: "Valid input (No Value)",
            args: { key: "claimed", condition: "is_not_empty" },
            expected: '[gd_post_badge key="claimed" condition="is_not_empty"]'
        },
        {
            name: "Invalid key",
            args: { key: "invalid_key", condition: "is_equal", value: "1" },
            error: true
        }
    ];

    for (const test of testCases) {
        console.log(`Running test: ${test.name}`);
        const result = await handleGdPostBadge(test.args);

        if (test.error) {
            if (result.isError) {
                console.log("PASS: Correctly returned error");
            } else {
                console.error("FAIL: Expected error but got success");
            }
        } else {
            if (result.isError) {
                console.error(`FAIL: Unexpected error: ${result.content[0].text}`);
            } else {
                const text = result.content[0].text;
                if (text === test.expected) {
                    console.log(`PASS: Output matches expected: ${text}`);
                } else {
                    console.error(`FAIL: Expected '${test.expected}' but got '${text}'`);
                }
            }
        }
        console.log("---");
    }
}

test();
