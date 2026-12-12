from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    # Step 1: Launch browser
    browser = p.chromium.launch(headless=False)  # Set headless=False to see the browser window

    page = browser.new_page()

    # Step 2: Open Cricbuzz
    page.goto("https://www.cricbuzz.com/")

    # Step 3: Find all matching NZ vs IND links
    matches = page.locator(
        'a[href="/live-cricket-scores/161296/nz-vs-ind-2nd-test-india-tour-of-new-zealand-2026"]'
    )

    # Step 4: Count matching links
    print("Matching links:", matches.count())

    # Step 5: Select the third link
    match = matches.nth(2)

    # Step 6: Wait until the link is visible
    match.wait_for(state="visible", timeout=30000)

    # Step 7: Click the match
    match.click()

    # Step 8: Print current URL
    print("Current URL:", page.url)

    # Step 9: Locate team name and runs
    score_locator_team = page.locator(
        '#miniscore-branding-container > div > div.px-4.py-2.justify-between.items-center.hidden.tb\\:flex > div.flex.flex-col.gap-\\[5px\\].py-1 > div.flex.flex-col.gap-0 > div:nth-child(2) > div > div.mr-2'
    )

    # Step 10: Locate wickets and overs
    score_locator = page.locator(
        '#miniscore-branding-container > div > div.px-4.py-2.justify-between.items-center.hidden.tb\\:flex > div.flex.flex-col.gap-\\[5px\\].py-1 > div.flex.flex-col.gap-0 > div:nth-child(2) > div > div.flex'
    )

    # Step 11: Locate match status
    score_locator_desc = page.locator(
        '#miniscore-branding-container > div > div.px-4.py-2.justify-between.items-center.hidden.tb\\:flex > div.flex.flex-col.gap-\\[5px\\].py-1 > div.text-cbTxtLive'
    )

    # Step 12: Wait for score elements
    score_locator_team.wait_for(state="visible", timeout=30000)
    score_locator.wait_for(state="visible", timeout=30000)
    score_locator_desc.wait_for(state="visible", timeout=30000)

    # Step 13: Print live score in a single line
    team_score = score_locator_team.inner_text()
    wickets_overs = score_locator.inner_text().replace("\n", " ")
    match_status = score_locator_desc.inner_text()

    print("Live Score:", team_score, wickets_overs)
    print("Match Status:", match_status)

    # Step 14: Capture screenshot
    page.screenshot(
    path=r"E:\AI\SocialEagle\10DPC\W1D3\score.png",
    full_page=False
    
    )

    print("Screenshot saved successfully!")

    # Step 15: Keep browser open
    input("Press Enter to close browser...")

    browser.close()
