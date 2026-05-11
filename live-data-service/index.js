const express = require('express');
const puppeteer = require('puppeteer-core');
const cors = require('cors');
const NodeCache = require('node-cache');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3001;
const cache = new NodeCache({ stdTTL: 60 });

app.use(cors());
app.use(express.json());

const CHROME_PATH = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const IPL_URL = "https://www.iplt20.com/matches/results";

/**
 * Fetches match data from iplt20.com using verified selectors
 */
async function fetchIPLMatches() {
    let browser;
    try {
        browser = await puppeteer.launch({
            executablePath: CHROME_PATH,
            headless: true,
            args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-web-security']
        });

        const page = await browser.newPage();
        await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36');

        console.log(`Navigating to ${IPL_URL}...`);
        await page.goto(IPL_URL, { waitUntil: 'networkidle2', timeout: 60000 });

        // Wait for cards to appear
        await page.waitForSelector('.vn-matchSchedule__card', { timeout: 20000 });

        const matches = await page.evaluate(() => {
            const cards = Array.from(document.querySelectorAll('.vn-matchSchedule__card'));
            return cards.map(card => {
                const teams = card.querySelectorAll('.vn-teamName');
                const scores = card.querySelectorAll('.vn-teamScore');
                
                return {
                    matchNumber: card.querySelector('.vn-matchOrder')?.textContent.trim() || "Match",
                    status: card.querySelector('.vn-matchStatus')?.textContent.trim() || "Scheduled",
                    venue: card.querySelector('.vn-venue')?.textContent.trim() || "TBD",
                    team1: teams[0]?.textContent.trim() || "TBD",
                    team2: teams[1]?.textContent.trim() || "TBD",
                    score: {
                        team1: scores[0]?.textContent.trim() || "0/0",
                        team2: scores[1]?.textContent.trim() || "0/0"
                    }
                };
            });
        });

        await browser.close();
        return matches;

    } catch (error) {
        if (browser) await browser.close();
        console.error("IPL Scraping Error:", error.message);
        throw error;
    }
}

app.get('/matches', async (req, res) => {
    const cachedData = cache.get('matches');
    if (cachedData) {
        return res.json({ source: 'cache', data: cachedData });
    }

    try {
        console.log("Fetching IPL data from iplt20.com...");
        const matches = await fetchIPLMatches();
        
        if (matches.length === 0) {
            return res.status(404).json({ error: "No matches found on iplt20.com" });
        }

        cache.set('matches', matches);
        res.json({ source: 'live', data: matches });

    } catch (error) {
        res.status(500).json({ error: "Failed to fetch IPL matches", details: error.message });
    }
});

app.listen(PORT, () => {
    console.log(`IPL Live Data Service running on http://localhost:${PORT}`);
});
