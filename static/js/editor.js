/* ============================================================
   ADV360 Editor — Core Editor JavaScript
   ============================================================ */

/**
 * Show a toast notification.
 */
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 0.3s';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/* ============================================================
   Key Capture — maps physical keypresses to ADV360 tokens
   ============================================================ */

/**
 * Maps KeyboardEvent.code to ADV360 action token strings.
 * This lets users press a key instead of remembering token codes.
 */
const KEY_CODE_TO_TOKEN = {
    // Letters
    KeyA: 'a', KeyB: 'b', KeyC: 'c', KeyD: 'd', KeyE: 'e',
    KeyF: 'f', KeyG: 'g', KeyH: 'h', KeyI: 'i', KeyJ: 'j',
    KeyK: 'k', KeyL: 'l', KeyM: 'm', KeyN: 'n', KeyO: 'o',
    KeyP: 'p', KeyQ: 'q', KeyR: 'r', KeyS: 's', KeyT: 't',
    KeyU: 'u', KeyV: 'v', KeyW: 'w', KeyX: 'x', KeyY: 'y',
    KeyZ: 'z',
    // Numbers (top row)
    Digit1: '1', Digit2: '2', Digit3: '3', Digit4: '4', Digit5: '5',
    Digit6: '6', Digit7: '7', Digit8: '8', Digit9: '9', Digit0: '0',
    // Punctuation & symbols
    Minus: 'hyph',
    Equal: 'eql',
    BracketLeft: 'obrk',
    BracketRight: 'cbrk',
    Backslash: 'bsls',
    Semicolon: 'scol',
    Quote: 'apos',
    Backquote: 'grav',
    Comma: 'comm',
    Period: 'perd',
    Slash: 'fsls',
    // Modifiers
    ShiftLeft: 'lshf',
    ShiftRight: 'rshf',
    ControlLeft: 'lctr',
    ControlRight: 'rctr',
    AltLeft: 'lalt',
    AltRight: 'ralt',
    MetaLeft: 'lwin',
    MetaRight: 'rwin',
    // Navigation
    ArrowUp: 'up',
    ArrowDown: 'down',
    ArrowLeft: 'left',
    ArrowRight: 'rght',
    Home: 'home',
    End: 'end',
    PageUp: 'pgup',
    PageDown: 'pgdn',
    Insert: 'ins',
    // Editing
    Backspace: 'bspc',
    Delete: 'del',
    Enter: 'ent',
    Tab: 'tab',
    Space: 'spc',
    Escape: 'esc',
    CapsLock: 'caps',
    // Function keys
    F1: 'f1', F2: 'f2', F3: 'f3', F4: 'f4', F5: 'f5', F6: 'f6',
    F7: 'f7', F8: 'f8', F9: 'f9', F10: 'f10', F11: 'f11', F12: 'f12',
    F13: 'f13', F14: 'f14', F15: 'f15', F16: 'f16', F17: 'f17', F18: 'f18',
    F19: 'f19', F20: 'f20', F21: 'f21', F22: 'f22', F23: 'f23', F24: 'f24',
    // System
    PrintScreen: 'prnt',
    ScrollLock: 'sclk',
    Pause: 'paus',
    ContextMenu: 'app',
    // Keypad
    NumLock: 'nmlk',
    NumpadDivide: 'kp/',
    NumpadMultiply: 'kp*',
    NumpadSubtract: 'kp-',
    NumpadAdd: 'kp+',
    NumpadEnter: 'kpen',
    Numpad0: 'kp0', Numpad1: 'kp1', Numpad2: 'kp2', Numpad3: 'kp3',
    Numpad4: 'kp4', Numpad5: 'kp5', Numpad6: 'kp6', Numpad7: 'kp7',
    Numpad8: 'kp8', Numpad9: 'kp9',
    NumpadDecimal: 'kp.',
    NumpadEqual: 'kp=',
};

/**
 * Resolve a KeyboardEvent to an ADV360 action token string.
 * Returns null if the key isn't mappable.
 */
function resolveKeyEvent(event) {
    return KEY_CODE_TO_TOKEN[event.code] || null;
}

/**
 * Activate key capture mode on a target element.
 * When active, the next keypress is captured, resolved to a token,
 * and passed to the callback. The capture then deactivates.
 *
 * @param {HTMLElement} triggerButton - The button that activates capture
 * @param {function(string)} onCapture - Called with the resolved token string
 */
function startKeyCapture(triggerButton, onCapture) {
    const originalText = triggerButton.textContent;
    triggerButton.textContent = 'Press a key...';
    triggerButton.classList.add('capturing');

    function handler(event) {
        // Don't capture Cmd+key combos (let them pass through for system shortcuts)
        if (event.metaKey && event.code !== 'MetaLeft' && event.code !== 'MetaRight') {
            return;
        }

        event.preventDefault();
        event.stopPropagation();

        const token = resolveKeyEvent(event);
        if (token) {
            onCapture(token);
            showToast(`Captured: ${token}`);
        } else {
            showToast('Key not recognized', 'error');
        }

        cleanup();
    }

    function clickOutside(event) {
        if (event.target !== triggerButton) {
            cleanup();
        }
    }

    function cleanup() {
        document.removeEventListener('keydown', handler, true);
        document.removeEventListener('click', clickOutside, true);
        triggerButton.textContent = originalText;
        triggerButton.classList.remove('capturing');
    }

    // Use capture phase to intercept before anything else
    document.addEventListener('keydown', handler, true);
    // Click outside to cancel
    setTimeout(() => {
        document.addEventListener('click', clickOutside, true);
    }, 100);
}
