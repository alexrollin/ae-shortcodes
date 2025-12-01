import React, { useState, useEffect } from 'react';
import { BADGE_KEYS, BADGE_CONDITIONS, generateShortcode, BadgeOptions } from '../utils/badge-validator';

// Theme Constants
const THEME = {
    primary: '#6750A4', // Deep Violet (MD3 standard-ish)
    onPrimary: '#FFFFFF',
    primaryContainer: '#EADDFF', // Lavender
    onPrimaryContainer: '#21005D',
    background: '#FFE1FF', // Very light lavender/pinkish
    surface: '#FFFBFE',
    outline: '#79747E',
    surfaceVariant: '#E7E0EC',
    onSurfaceVariant: '#49454F',
    radius: '20px',
    radiusSmall: '12px',
};

// Simplified Presets - only Key, Condition, Value (search)
const PRESETS = [
    { label: 'Claimed', options: { key: 'claimed', condition: 'is_not_empty' } },
    { label: 'Verified', options: { key: 'claimed', condition: 'is_not_empty' } }, // Same logic, style differs in WP
    { label: 'Recently Updated', options: { key: 'post_modified', condition: 'is_less_than', value: '+30' } },
    { label: 'New', options: { key: 'post_date', condition: 'is_less_than', value: '+30' } },
    { label: 'Watch', options: { key: 'favorite', condition: 'is_not_empty' } },
    { label: 'Call Now', options: { key: 'phone', condition: 'is_not_empty' } },
    { label: 'Distance to Post', options: { key: 'distance_to_post' } },
];

const BadgeForm: React.FC = () => {
    const [activeTab, setActiveTab] = useState<'presets' | 'configure' | 'result'>('presets');
    const [options, setOptions] = useState<BadgeOptions>({ key: 'none', condition: '' });
    const [shortcode, setShortcode] = useState('');

    useEffect(() => {
        try {
            const code = generateShortcode(options);
            setShortcode(code);
        } catch (e) {
            setShortcode('');
        }
    }, [options]);

    const handlePresetClick = (presetOptions: any) => {
        setOptions(presetOptions);
        setActiveTab('result');
    };

    const copyToClipboard = (text: string) => {
        navigator.clipboard.writeText(text);
    };

    const updateOption = (field: keyof BadgeOptions, value: string) => {
        setOptions(prev => ({ ...prev, [field]: value }));
    };

    // Styles
    const containerStyle: React.CSSProperties = {
        fontFamily: '"Roboto", "Segoe UI", sans-serif',
        padding: '24px',
        maxWidth: '400px', // Mobile-ish width
        margin: '0 auto',
        backgroundColor: THEME.surface,
        borderRadius: THEME.radius,
        boxShadow: '0 4px 8px rgba(0,0,0,0.1)',
        color: '#1C1B1F',
    };

    const headerStyle: React.CSSProperties = {
        fontSize: '22px',
        marginBottom: '24px',
        color: THEME.onSurfaceVariant,
        textAlign: 'center',
        fontWeight: 500,
    };

    const tabContainerStyle: React.CSSProperties = {
        display: 'flex',
        backgroundColor: THEME.surfaceVariant,
        borderRadius: '50px',
        padding: '4px',
        marginBottom: '24px',
    };

    const tabStyle = (isActive: boolean): React.CSSProperties => ({
        flex: 1,
        padding: '10px',
        border: 'none',
        borderRadius: '50px',
        backgroundColor: isActive ? THEME.primary : 'transparent',
        color: isActive ? THEME.onPrimary : THEME.onSurfaceVariant,
        fontWeight: 600,
        cursor: 'pointer',
        transition: 'all 0.2s ease',
    });

    const labelStyle: React.CSSProperties = {
        display: 'block',
        marginBottom: '8px',
        color: THEME.onSurfaceVariant,
        fontSize: '12px',
        fontWeight: 500,
        marginLeft: '4px',
    };

    const inputStyle: React.CSSProperties = {
        width: '100%',
        padding: '12px 16px',
        borderRadius: THEME.radiusSmall,
        border: `1px solid ${THEME.outline}`,
        fontSize: '16px',
        backgroundColor: THEME.surface,
        color: '#1C1B1F',
        boxSizing: 'border-box',
        marginBottom: '16px',
    };

    const buttonStyle: React.CSSProperties = {
        width: '100%',
        padding: '14px',
        backgroundColor: THEME.primary,
        color: THEME.onPrimary,
        border: 'none',
        borderRadius: '50px',
        cursor: 'pointer',
        fontWeight: 600,
        fontSize: '14px',
        textTransform: 'uppercase',
        letterSpacing: '1px',
        marginTop: '10px',
        boxShadow: '0 2px 4px rgba(0,0,0,0.2)',
    };

    const cardStyle: React.CSSProperties = {
        padding: '16px',
        borderRadius: THEME.radiusSmall,
        backgroundColor: THEME.primaryContainer,
        color: THEME.onPrimaryContainer,
        marginBottom: '12px',
        cursor: 'pointer',
        border: 'none',
        textAlign: 'left',
        transition: 'transform 0.1s',
    };

    const renderPresets = () => (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            {PRESETS.map((preset, idx) => (
                <button
                    key={idx}
                    onClick={() => handlePresetClick(preset.options)}
                    style={cardStyle}
                >
                    <div style={{ fontWeight: 'bold', marginBottom: '4px', fontSize: '14px' }}>{preset.label}</div>
                    <div style={{ fontSize: '11px', opacity: 0.8 }}>{preset.options.key}</div>
                </button>
            ))}
        </div>
    );

    const renderForm = () => (
        <div>
            <div>
                <label style={labelStyle}>Key</label>
                <select
                    value={options.key}
                    onChange={(e) => updateOption('key', e.target.value)}
                    style={inputStyle}
                >
                    {Object.entries(BADGE_KEYS).map(([k, label]) => (
                        <option key={k} value={k}>{label}</option>
                    ))}
                </select>
            </div>

            <div>
                <label style={labelStyle}>Condition</label>
                <select
                    value={options.condition}
                    onChange={(e) => updateOption('condition', e.target.value)}
                    style={inputStyle}
                >
                    <option value="">Select Condition</option>
                    {Object.entries(BADGE_CONDITIONS).map(([k, label]) => (
                        <option key={k} value={k}>{label}</option>
                    ))}
                </select>
            </div>

            <div>
                <label style={labelStyle}>Value (Search)</label>
                <input
                    type="text"
                    value={options.value || ''}
                    onChange={(e) => updateOption('value', e.target.value)}
                    style={inputStyle}
                    placeholder="Value to compare/search"
                />
            </div>

            <button onClick={() => setActiveTab('result')} style={buttonStyle}>
                GENERATE
            </button>
        </div>
    );

    const renderResult = () => (
        <div style={{ textAlign: 'center' }}>
            <div style={{
                marginBottom: '24px',
                padding: '32px',
                backgroundColor: '#F5F5F5',
                borderRadius: THEME.radiusSmall,
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'center',
                minHeight: '100px'
            }}>
                <div style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '8px 16px',
                    backgroundColor: '#6750A4',
                    color: '#fff',
                    borderRadius: '16px',
                    fontFamily: 'sans-serif',
                    fontWeight: 'bold',
                    boxShadow: '0 2px 4px rgba(0,0,0,0.2)'
                }}>
                    {/* Simplified preview since we don't have style options anymore */}
                    <span>{options.key}</span>
                </div>
            </div>

            <div style={{ marginBottom: '20px', textAlign: 'left' }}>
                <label style={labelStyle}>Shortcode</label>
                <div style={{ position: 'relative' }}>
                    <input
                        readOnly
                        value={shortcode}
                        style={{ ...inputStyle, paddingRight: '40px', fontFamily: 'monospace', fontSize: '13px', backgroundColor: '#F5F5F5' }}
                    />
                    <button
                        onClick={() => copyToClipboard(shortcode)}
                        style={{
                            position: 'absolute',
                            right: '8px',
                            top: '50%',
                            transform: 'translateY(-60%)',
                            background: 'none',
                            border: 'none',
                            color: THEME.primary,
                            cursor: 'pointer',
                            fontWeight: 'bold'
                        }}
                    >
                        COPY
                    </button>
                </div>
            </div>

            <div style={{ marginBottom: '20px', textAlign: 'left' }}>
                <label style={labelStyle}>Block</label>
                <div style={{ position: 'relative' }}>
                    <input
                        readOnly
                        value={`<!-- wp:shortcode -->\n${shortcode}\n<!-- /wp:shortcode -->`}
                        style={{ ...inputStyle, paddingRight: '40px', fontFamily: 'monospace', fontSize: '13px', backgroundColor: '#F5F5F5' }}
                    />
                    <button
                        onClick={() => copyToClipboard(`<!-- wp:shortcode -->\n${shortcode}\n<!-- /wp:shortcode -->`)}
                        style={{
                            position: 'absolute',
                            right: '8px',
                            top: '50%',
                            transform: 'translateY(-60%)',
                            background: 'none',
                            border: 'none',
                            color: THEME.primary,
                            cursor: 'pointer',
                            fontWeight: 'bold'
                        }}
                    >
                        COPY
                    </button>
                </div>
            </div>

            <button
                onClick={() => setActiveTab('presets')}
                style={{ ...buttonStyle, backgroundColor: 'transparent', color: THEME.primary, border: `1px solid ${THEME.outline}` }}
            >
                BACK
            </button>
        </div>
    );

    return (
        <div style={{ minHeight: '100vh', padding: '20px', backgroundColor: THEME.background, display: 'flex', justifyContent: 'center', alignItems: 'flex-start' }}>
            <div style={containerStyle}>
                <h2 style={headerStyle}>
                    {activeTab === 'result' ? 'Result' : 'Configure Badge'}
                </h2>

                {activeTab !== 'result' && (
                    <div style={tabContainerStyle}>
                        <button
                            onClick={() => setActiveTab('presets')}
                            style={tabStyle(activeTab === 'presets')}
                        >
                            Presets
                        </button>
                        <button
                            onClick={() => setActiveTab('configure')}
                            style={tabStyle(activeTab === 'configure')}
                        >
                            Configure
                        </button>
                    </div>
                )}

                {activeTab === 'presets' && renderPresets()}
                {activeTab === 'configure' && renderForm()}
                {activeTab === 'result' && renderResult()}
            </div>
        </div>
    );
};

export default BadgeForm;
