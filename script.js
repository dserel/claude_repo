(function () {
    const teamSelect = document.getElementById("team-select");
    const refereeSelect = document.getElementById("referee-select");
    const summaryEl = document.getElementById("summary");
    const gamesBody = document.getElementById("games-body");
    const gamesCount = document.getElementById("games-count");
    const resetBtn = document.getElementById("reset-btn");
    const refModeRadios = document.querySelectorAll('input[name="ref-mode"]');

    function populateSelect(selectEl, items) {
        const sorted = [...items].sort((a, b) => a.localeCompare(b, "el"));
        for (const item of sorted) {
            const option = document.createElement("option");
            option.value = item;
            option.textContent = item;
            selectEl.appendChild(option);
        }
    }

    function getSelected(selectEl) {
        return Array.from(selectEl.selectedOptions).map(o => o.value);
    }

    function getRefMode() {
        const checked = document.querySelector('input[name="ref-mode"]:checked');
        return checked ? checked.value : "any";
    }

    function formatDate(iso) {
        const [y, m, d] = iso.split("-");
        return `${d}/${m}/${y}`;
    }

    function gameMatchesReferees(game, selectedRefs, mode) {
        if (selectedRefs.length === 0) return true;
        if (mode === "all") {
            return selectedRefs.every(r => game.referees.includes(r));
        }
        return selectedRefs.some(r => game.referees.includes(r));
    }

    function gameInvolvesAnyTeam(game, selectedTeams) {
        return selectedTeams.includes(game.homeTeam) || selectedTeams.includes(game.awayTeam);
    }

    function outcomeForTeam(game, team) {
        if (game.homeTeam === team) {
            return game.homeScore > game.awayScore ? "win" : "loss";
        }
        if (game.awayTeam === team) {
            return game.awayScore > game.homeScore ? "win" : "loss";
        }
        return null;
    }

    function render() {
        const teams = getSelected(teamSelect);
        const refs = getSelected(refereeSelect);
        const mode = getRefMode();

        if (teams.length === 0 || refs.length === 0) {
            summaryEl.innerHTML = `
                <div class="empty-state">
                    <p>Επίλεξε τουλάχιστον <strong>μία ομάδα</strong> και <strong>έναν διαιτητή</strong> για να δεις το ιστορικό.</p>
                </div>`;
            gamesBody.innerHTML = "";
            gamesCount.textContent = "";
            return;
        }

        const filtered = GAMES.filter(g =>
            gameInvolvesAnyTeam(g, teams) && gameMatchesReferees(g, refs, mode)
        );

        const perTeamStats = teams.map(team => {
            const teamGames = filtered.filter(g => g.homeTeam === team || g.awayTeam === team);
            let wins = 0;
            let losses = 0;
            for (const g of teamGames) {
                const o = outcomeForTeam(g, team);
                if (o === "win") wins++;
                else if (o === "loss") losses++;
            }
            const total = wins + losses;
            const pct = total > 0 ? (wins / total) * 100 : 0;
            return { team, wins, losses, total, pct };
        });

        const totalWins = perTeamStats.reduce((s, x) => s + x.wins, 0);
        const totalLosses = perTeamStats.reduce((s, x) => s + x.losses, 0);
        const totalGames = totalWins + totalLosses;
        const overallPct = totalGames > 0 ? (totalWins / totalGames) * 100 : 0;

        const refLabel = refs.length === 1
            ? `τον διαιτητή <strong>${refs[0]}</strong>`
            : `${mode === "all" ? "και τους" : "οποιονδήποτε από τους"} διαιτητές <strong>${refs.join(", ")}</strong>`;

        const teamLabel = teams.length === 1
            ? `την ομάδα <strong>${teams[0]}</strong>`
            : `τις ομάδες <strong>${teams.join(", ")}</strong>`;

        const summaryCards = `
            <div class="stat-card">
                <span class="stat-label">Σύνολο αγώνων</span>
                <span class="stat-value">${totalGames}</span>
            </div>
            <div class="stat-card wins">
                <span class="stat-label">Νίκες</span>
                <span class="stat-value">${totalWins}</span>
            </div>
            <div class="stat-card losses">
                <span class="stat-label">Ήττες</span>
                <span class="stat-value">${totalLosses}</span>
            </div>
            <div class="stat-card pct">
                <span class="stat-label">Ποσοστό νικών</span>
                <span class="stat-value">${overallPct.toFixed(1)}%</span>
            </div>
            <div class="stat-context">
                Ρεκόρ για ${teamLabel} με ${refLabel}.
            </div>
        `;

        const breakdown = teams.length > 1
            ? `<div class="stat-context">${perTeamStats.map(s =>
                `<strong>${s.team}</strong>: ${s.wins}-${s.losses} (${s.total ? s.pct.toFixed(1) : "0.0"}%)`
              ).join(" &nbsp;·&nbsp; ")}</div>`
            : "";

        summaryEl.innerHTML = summaryCards + breakdown;

        if (filtered.length === 0) {
            gamesBody.innerHTML = `<tr><td colspan="6" class="no-results">Δεν βρέθηκαν αγώνες για τα συγκεκριμένα κριτήρια.</td></tr>`;
            gamesCount.textContent = "0 αγώνες";
            return;
        }

        const rows = filtered.map(g => {
            const involvedTeam = teams.find(t => t === g.homeTeam || t === g.awayTeam);
            const outcome = involvedTeam ? outcomeForTeam(g, involvedTeam) : null;
            const outcomeBadge = outcome
                ? `<span class="outcome ${outcome}">${outcome === "win" ? "Νίκη" : "Ήττα"}</span>`
                : "—";

            const homeClass = teams.includes(g.homeTeam) ? "team-strong" : "";
            const awayClass = teams.includes(g.awayTeam) ? "team-strong" : "";
            const refList = g.referees
                .map(r => refs.includes(r) ? `<strong>${r}</strong>` : r)
                .join(", ");

            return `
                <tr>
                    <td>${formatDate(g.date)}</td>
                    <td class="${homeClass}">${g.homeTeam}</td>
                    <td class="num">${g.homeScore} - ${g.awayScore}</td>
                    <td class="${awayClass}">${g.awayTeam}</td>
                    <td>${refList}</td>
                    <td>${outcomeBadge}</td>
                </tr>
            `;
        }).join("");

        gamesBody.innerHTML = rows;
        gamesCount.textContent = `${filtered.length} ${filtered.length === 1 ? "αγώνας" : "αγώνες"}`;
    }

    function reset() {
        for (const opt of teamSelect.options) opt.selected = false;
        for (const opt of refereeSelect.options) opt.selected = false;
        const anyRadio = document.querySelector('input[name="ref-mode"][value="any"]');
        if (anyRadio) anyRadio.checked = true;
        render();
    }

    populateSelect(teamSelect, TEAMS);
    populateSelect(refereeSelect, REFEREES);

    teamSelect.addEventListener("change", render);
    refereeSelect.addEventListener("change", render);
    refModeRadios.forEach(r => r.addEventListener("change", render));
    resetBtn.addEventListener("click", reset);

    render();
})();
