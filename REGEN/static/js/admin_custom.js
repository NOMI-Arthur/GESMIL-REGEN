document.addEventListener('DOMContentLoaded', function () {
    if (window.jzGroupsInitialized) return;
    window.jzGroupsInitialized = true;
    console.log("✨ jzGroups: admin_custom.js chargé");

    const groups = [
        { title: 'Suivi du personnel', models: ['militaire', 'commandant'] },
        { title: 'Suivi des formations', models: ['etatmajor', 'bureau', 'groupement', 'compagnie', 'section'] },
        { title: 'Suivi de la carrière', models: ['carriere'] },
    ];

    function getAdminAnchors() {
        return Array.from(document.querySelectorAll('.nav-sidebar a[href*="/admin/"]'));
    }

    function getModelFromAnchor(a) {
        try {
            const url = new URL(a.href, window.location.origin);
            const parts = url.pathname.split('/').filter(Boolean);
            if (parts.length >= 3 && parts[0].toLowerCase() === 'admin') {
                return { app: parts[1].toLowerCase(), model: parts[2].toLowerCase() };
            }
        } catch (e) {
            console.error('Erreur parsing URL:', e);
        }
        return null;
    }

    function insertHeadingBefore(anchor, title) {
        if (!anchor) return false;
        const li = anchor.closest('li');
        if (!li || !li.parentNode) return false;
        const prev = li.previousElementSibling;
        if (prev && prev.classList.contains('jz-group-heading')) return true;

        const headingLi = document.createElement('li');
        headingLi.className = 'jz-group-heading';
        headingLi.innerHTML = `<span class="jz-group-title">${title}</span>`;
        li.parentNode.insertBefore(headingLi, li);
        return true;
    }

    function placeGroupHeadings() {
        const anchors = getAdminAnchors();
        if (!anchors.length) {
            console.warn("Aucun lien admin trouvé");
            return;
        }

        const map = {};
        for (const a of anchors) {
            const parsed = getModelFromAnchor(a);
            if (parsed && parsed.model) {
                map[parsed.model] = a;
                map[`${parsed.app}/${parsed.model}`] = a;
            }
        }

        groups.forEach(group => {
            for (const m of group.models) {
                let a = map[m] || map[`regen/${m}`];
                if (!a) {
                    a = anchors.find(x => x.textContent && x.textContent.toLowerCase().includes(m));
                }
                if (a) {
                    insertHeadingBefore(a, group.title);
                    break;
                }
            }
        });
    }

    placeGroupHeadings();

    const sidebar = document.querySelector('.main-sidebar, .sidebar');
    if (sidebar) {
        const observer = new MutationObserver(() => {
            if (window.jzGroupsObserverTimer) clearTimeout(window.jzGroupsObserverTimer);
            window.jzGroupsObserverTimer = setTimeout(() => {
                placeGroupHeadings();
            }, 200);
        });
        observer.observe(sidebar, { childList: true, subtree: true });
    } else {
        console.warn("Sidebar non trouvée");
    }
});