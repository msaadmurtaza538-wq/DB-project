// Presentation helpers only: mobile menu, table search, inline form errors.
(() => {
    const toggle = document.getElementById('navToggle');
    const setNav = open => {
        document.body.classList.toggle('nav-open', open);
        if (toggle) toggle.setAttribute('aria-expanded', open);
    };
    if (toggle) toggle.addEventListener('click', () => setNav(true));
    document.getElementById('navBackdrop')?.addEventListener('click', () => setNav(false));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') setNav(false); });

    document.querySelectorAll('input[data-search]').forEach(input => {
        const table = document.querySelector(input.dataset.search);
        if (!table) return;
        const rows = [...table.querySelectorAll('tbody tr[data-row]')];
        const none = table.querySelector('tr[data-no-match]');
        input.addEventListener('input', () => {
            const term = input.value.trim().toLowerCase();
            let shown = 0;
            rows.forEach(row => {
                row.hidden = !row.textContent.toLowerCase().includes(term);
                if (!row.hidden) shown++;
            });
            if (none) none.hidden = shown > 0 || rows.length === 0;
        });
    });

    // Show the browser's own validation message under the field instead of in a popup.
    const holder = el => el.closest('[data-field]') || el.parentElement;
    document.addEventListener('invalid', e => {
        const el = e.target;
        e.preventDefault();
        el.classList.add('is-invalid');
        el.setAttribute('aria-invalid', 'true');
        let msg = holder(el).querySelector('.field-error');
        if (!msg) {
            msg = document.createElement('div');
            msg.className = 'field-error';
            holder(el).appendChild(msg);
        }
        msg.textContent = el.validationMessage;
        if (el.form && el.form.querySelector('input:invalid, select:invalid') === el) el.focus();
    }, true);
    ['input', 'change'].forEach(type => document.addEventListener(type, e => {
        const el = e.target;
        if (!el.matches('input, select')) return;
        el.classList.remove('is-invalid');
        el.removeAttribute('aria-invalid');
        holder(el).querySelector('.field-error')?.remove();
    }));
})();
