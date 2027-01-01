// Store only the latest event for each visitor during this page session.
(() => {
    const history = new Map();
    const visitor = document.querySelector('#visitor');
    const video = document.querySelector('#memory-take');
    const buttons = [...document.querySelectorAll('[data-history]')];
    function playEncounter() {
        const event = history.get(visitor.value) || 'first';
        const source = 'recognition/' + event + '.mp4';
        if (video.getAttribute('src') !== source) {
            video.src = source;
        } else {
            video.currentTime = 0;
        }
        for (const button of buttons) {
            const active = button.dataset.history === event;
            button.setAttribute('aria-pressed', String(active));
            if (active) {
                document.querySelector('#readout').textContent = [
                    visitor.selectedOptions[0].text, button.firstChild.textContent.trim(),
                    button.querySelector('span').textContent
                ].join(' · ');
            }
        }
        video.play().catch(() => { /* Native video controls remain available. */ });
    }
    for (const button of buttons) {
        button.addEventListener('click', () => {
            const event = button.dataset.history;
            if (event === 'first') history.delete(visitor.value);
            else history.set(visitor.value, event);
            playEncounter();
        });
    }
    visitor.value = 'a';
    visitor.addEventListener('change', playEncounter);
    document.querySelector('#choices').hidden = false;
})();
