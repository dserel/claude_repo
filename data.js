// Δείγμα δεδομένων για την εφαρμογή ιστορικού ομάδων-διαιτητών μπάσκετ.
// Πρόσθεσε ή τροποποίησε εγγραφές εδώ για να φέρεις πραγματικά δεδομένα.

const TEAMS = [
    "Παναθηναϊκός",
    "Ολυμπιακός",
    "ΑΕΚ",
    "ΠΑΟΚ",
    "Άρης",
    "Προμηθέας Πάτρας",
    "Περιστέρι",
    "Κολοσσός Ρόδου",
    "Λάρισα",
    "Καρδίτσα",
    "Ηρακλής",
    "Μαρούσι"
];

const REFEREES = [
    "Αναστόπουλος",
    "Παππάς",
    "Φωτίου",
    "Καραγιάννης",
    "Σμοίλης",
    "Πιτσίλκας",
    "Συναδινός",
    "Καλογερόπουλος",
    "Νικολόπουλος",
    "Πιστιόλης"
];

// Κάθε αγώνας: { date, homeTeam, awayTeam, homeScore, awayScore, referees: [] }
// Αυτά είναι ενδεικτικά δεδομένα για επίδειξη της λειτουργικότητας.
const GAMES = (function generateSampleGames() {
    const seed = (function () {
        let s = 1337;
        return function () {
            s = (s * 9301 + 49297) % 233280;
            return s / 233280;
        };
    })();

    const rand = (min, max) => Math.floor(seed() * (max - min + 1)) + min;
    const pick = arr => arr[Math.floor(seed() * arr.length)];

    const games = [];
    const startYear = 2019;
    const endYear = 2025;

    for (let year = startYear; year <= endYear; year++) {
        for (let i = 0; i < 60; i++) {
            let home = pick(TEAMS);
            let away = pick(TEAMS);
            while (away === home) away = pick(TEAMS);

            const homeScore = rand(62, 105);
            const awayScore = rand(62, 105);
            if (homeScore === awayScore) continue;

            const refCount = rand(2, 3);
            const refs = [];
            while (refs.length < refCount) {
                const r = pick(REFEREES);
                if (!refs.includes(r)) refs.push(r);
            }

            const month = rand(1, 12);
            const day = rand(1, 28);
            const date = `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;

            games.push({
                date,
                homeTeam: home,
                awayTeam: away,
                homeScore,
                awayScore,
                referees: refs
            });
        }
    }

    games.sort((a, b) => b.date.localeCompare(a.date));
    return games;
})();
