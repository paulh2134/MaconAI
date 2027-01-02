#!/usr/bin/env python3
"""Write the seven pages, which share one header and footer.  Run after editing a page below."""
from pathlib import Path

NAME = "Macon Daybook"
PAGES = {
 "index": ("Today", "Local headlines, commission decisions, contracts and crash data for Macon, Georgia.", """
<h1 class="sr">Today in Macon</h1>
<div class="columns">
 <section aria-labelledby="h-news">
  <h2 id="h-news" class="sr">Headlines</h2>
  <div class="controls">
   <div class="segments" role="group" aria-label="Which stories">
    <button data-show="macon" aria-pressed="true">Macon-Bibb</button><button data-show="crime" aria-pressed="false">Crime and safety</button><button data-show="all" aria-pressed="false">All Central Georgia</button>
   </div>
   <label class="search"><span class="sr">Search headlines</span><input type="search" id="news-search" placeholder="Search headlines"></label>
  </div>
  <div id="news"></div>
  <button id="more" class="button" hidden>Show more headlines</button>
  <p class="quiet" id="news-updated" role="status" style="margin-top:1.2rem"></p>
 </section>
 <aside>
  <section id="next" class="next" hidden></section>
  <section class="next" data-until="2027-03-16"><h2>Next election</h2><p><strong>Tuesday, March 16</strong></p><p>Sales tax vote. Register by February 16.</p><p><a href="elections.html">See dates and deadlines</a></p></section>
  <section aria-labelledby="h-hall"><h2 id="h-hall">From City Hall</h2><div id="latest"></div></section>
  <section aria-labelledby="h-contracts"><h2 id="h-contracts">Newest approved contracts</h2><ul id="newest" class="rows"></ul><p><a href="contracts.html">Search all contracts</a></p></section>
  <section aria-labelledby="h-crash"><h2 id="h-crash">Car crashes</h2><p id="crash-year"></p><p><a href="crashes.html">See the crash map</a></p></section>
 </aside>
</div>""", ["today"]),
 "meetings": ("Meetings", "What the Macon-Bibb County Commission decided, in plain English.", """
<h1>Commission meetings</h1>
<p class="lead">The Macon-Bibb County Commission is Macon's city council and county commission in one. Here is what it voted on, with links to the official record.</p>
<label class="search wide"><span>Search every agenda since August 2025</span><input type="search" id="q" placeholder="Try “arena” or “Gray Highway”"></label>
<p class="quiet" id="count" role="status"></p>
<div id="meetings"></div>""", ["meetings"]),
 "contracts": ("Contracts", "Which companies have contracts with Macon-Bibb County, for how much, and for what.", """
<h1>Who the county pays</h1>
<p class="lead">Contracts, grants and purchase orders that went before the commission since August 2025.</p>
<form class="finder" id="finder" role="search">
 <label for="q">Search contracts</label>
 <div><input type="search" id="q" name="q" placeholder="Company or project" autocomplete="off" enterkeyhint="search"><button type="submit">Search</button></div>
 <p class="quiet">Try <button type="button" class="link">paving</button>, <button type="button" class="link">trash</button>, <button type="button" class="link">parks</button>, <button type="button" class="link">software</button> or <button type="button" class="link">legal</button></p>
 <fieldset><legend>Search by amount</legend>
  <label><span>At least</span><input type="text" id="min" name="min" inputmode="decimal" placeholder="No minimum" autocomplete="off"></label>
  <label><span>At most</span><input type="text" id="max" name="max" inputmode="decimal" placeholder="No maximum" autocomplete="off"></label>
  <button type="submit">Search</button>
 </fieldset>
</form>
<div class="controls">
 <label><span>Who</span><select id="type"><option value="company">Private companies</option><option value="nonprofit">Nonprofits and grants</option><option value="government">Government agencies</option><option value="">Everyone</option></select></label>
 <label><span>Vote</span><select id="status"><option value="">Any status</option><option value="approved">Approved</option><option value="unconfirmed">Not confirmed</option><option value="upcoming">Upcoming</option></select></label>
 <label><span>Sort by</span><select id="sort"><option value="date">Newest</option><option value="amount">Largest amount</option><option value="vendor">Name, A to Z</option></select></label>
</div>
<div class="found" role="status"><p class="quiet" id="count"></p><p id="more" hidden></p></div>
<table class="contracts"><thead><tr><th scope="col">Who</th><th scope="col">What for</th><th scope="col" class="num">Amount</th><th scope="col">Vote</th></tr></thead><tbody id="rows"></tbody></table>
<section class="notes"><h2>Reading this list</h2>
<ul><li><strong>It isn't every contract.</strong> Purchases that never go to a commission vote don't appear here.</li>
<li><strong>“Not confirmed” doesn't mean rejected.</strong> It means the minutes couldn't be read by computer, aren't posted yet, or show a different amount.</li>
<li><strong>Amounts can't be added up.</strong> Some are monthly, some are upper limits, and some are changes to earlier contracts. The amount search uses each figure as written, so $3,150 a month counts as $3,150.</li></ul></section>""", ["contracts"]),
 "crashes": ("Crashes", "Where car crashes happen in Macon-Bibb County, and how many.", """
<h1>Car crashes</h1>
<p class="lead">State records for Bibb County from January 1, 2021 through December 31, 2025. The state has not published 2026 yet.</p>
<div class="controls" id="filters">
 <label><span>Period</span><select id="period"><option value="2025">2025</option><option value="2024">2024</option><option value="2023">2023</option><option value="2022">2022</option><option value="2021">2021</option><option value="all">All five years</option><option value="custom">Custom dates</option></select></label>
 <label><span>From</span><input type="date" id="from" min="2021-01-01" max="2025-12-31"></label>
 <label><span>To</span><input type="date" id="to" min="2021-01-01" max="2025-12-31"></label>
 <label><span>Severity</span><select id="severity"><option value="all">All crashes</option><option value="injury">Any injury or death</option><option value="serious">Serious injury or death</option><option value="fatal">Deaths only</option></select></label>
</div>
<div class="figures" role="status"><p><strong class="figure" id="n-all">–</strong> <span id="n-label">crashes</span></p><p><strong class="figure" id="n-dead">–</strong> people killed</p><p><strong class="figure" id="n-day">–</strong> <span id="n-rate">a day on average</span></p></div>
<div id="map" aria-label="Map of crash locations"></div>
<p class="quiet">Numbers show how many crashes happened nearby. Select one to zoom in. Zoomed all the way in, a spot lists its most recent crashes.</p>
<div class="pair">
 <section><h2 id="chart-title">Crashes by month</h2><div id="chart"></div><details><summary>Show these numbers as a table</summary><table id="chart-table"><thead><tr><th scope="col">Period</th><th scope="col" class="num">Crashes</th></tr></thead><tbody></tbody></table></details></section>
 <section><h2>Where they happen most</h2><ol id="places" class="ranked"></ol></section>
</div>""", ["crashes"]),
 "taxes": ("Local taxes", "What local taxes people and businesses pay in Macon-Bibb County, Georgia, and what they fund.", """
<h1>Local taxes</h1>
<p class="lead">What you pay in Macon-Bibb County, who sets it, and where the money goes. There is one local government here, so there is no separate city tax.</p>
<p class="quiet">Rates checked January 1, 2027. This page is updated by hand, so follow the source links before making a decision.</p>
<section class="tax vote"><h2>A tax vote is set for March 16, 2027</h2>
<p>Voters will decide whether to keep a one-cent sales tax called OLOST, which is due to end December 31, 2027. Keeping it leaves the sales tax at 8%. The county says losing it would mean raising its property tax rate by 6.36 mills, from 9.575 to 15.935, to bring in the same money. <a href="elections.html">Voting dates and deadlines</a></p>
<p class="quiet">Sources: <a href="https://www.maconbibb.us/commission-calls-for-olost-renewal-referendum/">Macon-Bibb County</a>, <a href="https://macon-newsroom.com/29622/news/2027-preview-pt-2-garbage-bills-boosting-business-mall-changes-hands-tax-votes-crosswalks-napier-heights-revival/">The Macon Newsroom</a></p></section>
<section class="tax"><h2>Sales tax</h2>
<p><strong class="figure" data-figure="sales-total">8%</strong> on most purchases</p>
<table><thead><tr><th scope="col">Part</th><th scope="col">What it funds</th><th scope="col" class="num">Rate</th></tr></thead><tbody>
<tr><th scope="row">State</th><td>Georgia's state government</td><td class="num" data-figure="sales-part">4%</td></tr>
<tr><th scope="row">LOST</th><td>Everyday county services</td><td class="num" data-figure="sales-part">1%</td></tr>
<tr><th scope="row">OLOST</th><td>Everyday county services, in exchange for a lower property tax rate</td><td class="num" data-figure="sales-part">1%</td></tr>
<tr><th scope="row">SPLOST</th><td>County projects such as roads, public safety and recreation</td><td class="num" data-figure="sales-part">1%</td></tr>
<tr><th scope="row">ESPLOST</th><td>Bibb County school buildings and technology</td><td class="num" data-figure="sales-part">1%</td></tr>
</tbody></table>
<p><strong>Groceries are taxed at <span data-figure="groceries">4%</span>.</strong> Georgia doesn't charge its share on most food bought to eat at home, but the local pennies still apply.</p>
<p class="quiet">Source: <a href="https://dor.georgia.gov/sales-tax-rates-general">Georgia Department of Revenue</a>, rates for January through March 2027</p></section>
<section class="tax"><h2>Property tax</h2>
<p><strong class="figure" data-figure="mills-total">24.249</strong> mills, or about $24 for every $1,000 of taxable value</p>
<table><thead><tr><th scope="col">Part</th><th scope="col">Who sets it</th><th scope="col" class="num">Mills</th></tr></thead><tbody>
<tr><th scope="row">County</th><td>Macon-Bibb County Commission</td><td class="num" data-figure="mills-part">9.575</td></tr>
<tr><th scope="row">Schools</th><td>Bibb County Board of Education</td><td class="num" data-figure="mills-part">14.674</td></tr>
</tbody></table>
<p>These are the 2026 rates. New ones are usually set in late summer. Real estate bills are due in two parts, by October 15 and November 15.</p>
<h3>Example: a home worth <span data-figure="home-value">$200,000</span></h3>
<p>Georgia taxes 40% of a home's value, which is $80,000. The standard homestead exemption takes off <span data-figure="exemption">$7,000</span>, leaving <span data-figure="taxable">$73,000</span>. At 24.249 mills, the yearly tax is about <strong><span data-figure="bill">$1,770</span></strong>. Trash fees and other charges are separate.</p>
<h3>Homestead exemptions</h3>
<p>These lower the taxable value of the home you own and live in. The larger ones for people 65 and older were approved by voters in November 2026 and start with 2027 taxes, whatever your income.</p>
<table><thead><tr><th scope="col">Your age</th><th scope="col" class="num">Taken off the taxable value</th></tr></thead><tbody>
<tr><th scope="row">Under 65</th><td class="num">$7,000</td></tr>
<tr><th scope="row">65 to 74</th><td class="num">$17,000</td></tr>
<tr><th scope="row">75 to 84</th><td class="num">$32,000</td></tr>
<tr><th scope="row">85 and older</th><td class="num">All of it</td></tr>
</tbody></table>
<p>You have to apply, and the deadline for the standard exemption is April 1. Other exemptions exist, including some based on income.</p>
<p class="quiet">Sources: <a href="meetings.html#2026-09-09">county rate vote</a>, <a href="https://www.41nbc.com/bibb-county-school-board-millage-rate-tax-increase-moderate-risk/">school rate (41NBC)</a>, <a href="https://www.maconbibbtax.us/faq.html">Tax Commissioner</a>, <a href="https://www.bibbassessors.com/exemptions/">Board of Tax Assessors</a>, <a href="https://www.wpganews.com/2026/11/06/macon-bibb-voters-approve-senior-property-tax-relief-what-homeowners-need-know/">senior exemptions (WPGA)</a></p></section>
<section class="tax"><h2>Extra property taxes</h2>
<dl>
<dt>Blighted property</dt><dd>Up to <strong>30 times</strong> the county's normal rate on property officially declared blighted, under a change passed December 15, 2026. Homes people live in are exempt. Owners who fix the property can get a 75% discount. <a href="https://macon-newsroom.com/29484/news/blighted-property-owners-to-pay-30-times-tax-rate-to-fund-redevelopment/">The Macon Newsroom</a></dd>
<dt>Downtown business district</dt><dd><strong>5 mills</strong> more on property downtown that isn't residential, used for the district itself. This is the rate reported when the district was renewed in 2023. <a href="https://middlegeorgiaceo.com/features/2023/08/downtown-macons-business-improvement-district-reinstated-and-expanded-fueling-economic-growth">Middle Georgia CEO</a></dd>
</dl></section>
<section class="tax"><h2>Cars</h2>
<dl><dt>Title tax</dt><dd><strong>7%</strong> of a vehicle's value, paid once when you title it, in place of sales tax. People moving to Georgia pay 3% on cars they bring with them. The state sets this tax. <a href="https://dor.georgia.gov/motor-vehicles/vehicle-registration-license-plates/vehicle-taxes-title-ad-valorem-tax-tavt-and">Georgia Department of Revenue</a></dd></dl></section>
<section class="tax"><h2>Hotels and short-term rentals</h2>
<dl><dt>Hotel-motel tax</dt><dd><strong>8%</strong> of the room charge. It supports tourism, museums and county recreation. <a href="https://library.municode.com/ga/Macon-Bibb_County/codes/code_of_ordinances?nodeId=PTIIICOOR_CH26TARE_ARTIIIHOMOEXTA">County code</a></dd>
<dt>Macon Tourism Tax</dt><dd><strong>$3 a night</strong>, or $1.50 a night when seven or more nights are paid for at once. Written agreements for more than 30 days are exempt. It began January 1, 2026. <a href="https://images-governmentwindow.s3.amazonaws.com/resources/sites/bibbcountyga/docs/Tourism%20Tax%20Guide%2011-14-25.pdf">County guide</a></dd></dl></section>
<section class="tax"><h2>Businesses</h2>
<dl><dt>Occupation tax</dt><dd><strong>$39 per employee</strong> a year, plus a $65 administrative fee. Often called a business license. <a href="https://library.municode.com/ga/Macon-Bibb_County/codes/code_of_ordinances?nodeId=PTIIICOOR_CH26TARE_ARTVIIOCTA">County code</a></dd>
<dt>Alcohol</dt><dd><strong>5 cents</strong> per 12 ounces of packaged beer, $6 per standard keg, and <strong>22 cents</strong> per liter of wine or liquor. Sellers pay it, so it's usually built into the price. <a href="https://library.municode.com/ga/Macon-Bibb_County/codes/code_of_ordinances?nodeId=PTIIICOOR_CH4ALBE_ARTVIIEXTA">County code</a></dd>
<dt>Insurance</dt><dd><strong>1%</strong> of life, accident and sickness premiums, and <strong>2.5%</strong> of most others. Insurance companies pay it. <a href="https://library.municode.com/ga/Macon-Bibb_County/codes/code_of_ordinances?nodeId=PTIIICOOR_CH26TARE_ARTVLIFETAINCOPR">County code</a></dd></dl></section>
<section class="tax"><h2>What isn't here</h2>
<p>This page doesn't list fees such as trash pickup and alcohol licenses, state and federal income taxes, or some smaller business taxes, such as those on banks. We didn't find a rate for mixed drinks in the county code's alcohol tax section.</p></section>""", []),
 "elections": ("Local elections", "Local election dates for every office in Macon-Bibb County, Georgia, with registration deadlines and early voting.", """
<h1>Local elections</h1>
<p class="lead">When Macon-Bibb votes next, the deadlines to take part, and when each local office is up for election.</p>
<p class="quiet">Dates checked January 1, 2027. This page is updated by hand, so confirm with the <a href="https://www.maconbibb.us/board-of-elections/">Board of Elections</a> before you go.</p>
<section class="tax vote"><h2>March 16, 2027: sales tax vote</h2>
<p>Voters will decide whether to keep OLOST, a one-cent local sales tax, for five more years. It helps pay for county services and lower property taxes. <a href="taxes.html">What the result would mean for taxes</a></p>
<table class="dates"><thead><tr><th scope="col">Date</th><th scope="col">What happens</th></tr></thead><tbody>
<tr data-day="2027-02-16"><th scope="row"><time datetime="2027-02-16" data-key="register">Tuesday, February 16</time></th><td>Last day to register to vote or update your address</td></tr>
<tr data-day="2027-02-22"><th scope="row"><time datetime="2027-02-22" data-key="early-start">Monday, February 22</time></th><td>Early voting is expected to start</td></tr>
<tr data-day="2027-03-05"><th scope="row"><time datetime="2027-03-05" data-key="absentee">Friday, March 5</time></th><td>Expected last day to ask for an absentee ballot</td></tr>
<tr data-day="2027-03-12"><th scope="row"><time datetime="2027-03-12" data-key="early-end">Friday, March 12</time></th><td>Early voting is expected to end</td></tr>
<tr data-day="2027-03-16"><th scope="row"><time datetime="2027-03-16" data-key="election">Tuesday, March 16</time></th><td><strong>Election day.</strong> Polls are open 7 a.m. to 7 p.m.</td></tr>
</tbody></table>
<p>“Expected” dates come from Georgia's election rules. The county hadn't posted its early voting schedule when we checked.</p>
<p class="quiet">Sources: <a href="https://www.maconbibb.us/wp-content/uploads/2026/12/AGENDA-DECEMBER-17-2026.pdf">Board of Elections agenda</a>, <a href="https://www.vote411.org/upcoming/33/events">League of Women Voters deadlines</a>, <a href="https://www.vote411.org/georgia">Georgia voting rules</a>, <a href="meetings.html#2026-11-03">commission vote</a></p></section>
<section class="tax"><h2>When each local office is next elected</h2>
<p>No local office is due for a regular election in 2027. These are the expected dates for each one, based on four-year terms and Georgia's election rules. The state hasn't published its 2028 or 2030 calendar yet.</p>
<p>Some offices are decided in May. For offices that run by party, May is the primary and November is the final vote.</p>
<h3>County government</h3>
<table class="dates"><thead><tr><th scope="col">Office</th><th scope="col">Next election day</th></tr></thead><tbody>
<tr data-office data-day="2028-05-23"><th scope="row">Mayor</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2028-05-23"><th scope="row">Commission, districts 1 through 9</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2028-11-07"><th scope="row">Sheriff</th><td>Primary: <time datetime="2028-05-23">Tuesday, May 23, 2028</time><br>Final vote: <time datetime="2028-11-07">Tuesday, November 7, 2028</time></td></tr>
<tr data-office data-day="2028-11-07"><th scope="row">Tax commissioner</th><td>Primary: <time datetime="2028-05-23">Tuesday, May 23, 2028</time><br>Final vote: <time datetime="2028-11-07">Tuesday, November 7, 2028</time></td></tr>
<tr data-office data-day="2028-05-23"><th scope="row">Coroner</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
</tbody></table>
<h3>Schools and water</h3>
<table class="dates"><thead><tr><th scope="col">Office</th><th scope="col">Next election day</th></tr></thead><tbody>
<tr data-office data-day="2028-05-23"><th scope="row">School board, districts 1 through 6</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2030-05-21"><th scope="row">School board, at-large posts 7 and 8</th><td><time datetime="2030-05-21">Tuesday, May 21, 2030</time></td></tr>
<tr data-office data-day="2028-05-23"><th scope="row">Water authority, districts 2 and 3</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2030-05-21"><th scope="row">Water authority, chair and districts 1 and 4</th><td><time datetime="2030-05-21">Tuesday, May 21, 2030</time></td></tr>
</tbody></table>
<h3>Courts</h3>
<table class="dates"><thead><tr><th scope="col">Office</th><th scope="col">Next election day</th></tr></thead><tbody>
<tr data-office data-day="2028-11-07"><th scope="row">District attorney</th><td>Primary: <time datetime="2028-05-23">Tuesday, May 23, 2028</time><br>Final vote: <time datetime="2028-11-07">Tuesday, November 7, 2028</time></td></tr>
<tr data-office data-day="2028-11-07"><th scope="row">Solicitor-general</th><td>Primary: <time datetime="2028-05-23">Tuesday, May 23, 2028</time><br>Final vote: <time datetime="2028-11-07">Tuesday, November 7, 2028</time></td></tr>
<tr data-office data-day="2028-11-07"><th scope="row">Clerk of Superior Court</th><td>Primary: <time datetime="2028-05-23">Tuesday, May 23, 2028</time><br>Final vote: <time datetime="2028-11-07">Tuesday, November 7, 2028</time></td></tr>
<tr data-office data-day="2028-05-23"><th scope="row">Probate Court judge</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2028-05-23"><th scope="row">Superior Court, Monroe seat</th><td><time datetime="2028-05-23">Tuesday, May 23, 2028</time></td></tr>
<tr data-office data-day="2030-05-21"><th scope="row">Superior Court, Marsh, Mincey, Raymond and Smith seats</th><td><time datetime="2030-05-21">Tuesday, May 21, 2030</time></td></tr>
<tr data-office data-day="2030-05-21"><th scope="row">State Court, both judges</th><td><time datetime="2030-05-21">Tuesday, May 21, 2030</time></td></tr>
<tr data-office data-day="2030-05-21"><th scope="row">Civil and Magistrate Court judge</th><td><time datetime="2030-05-21">Tuesday, May 21, 2030</time></td></tr>
</tbody></table>
<h3>If no one wins a majority</h3>
<table class="dates"><thead><tr><th scope="col">Election</th><th scope="col">Expected runoff</th></tr></thead><tbody>
<tr data-day="2028-06-20"><th scope="row"><time datetime="2028-05-23" data-key="may-2028">Tuesday, May 23, 2028</time></th><td><time datetime="2028-06-20" data-key="may-runoff-2028">Tuesday, June 20, 2028</time></td></tr>
<tr data-day="2028-12-05"><th scope="row"><time datetime="2028-11-07" data-key="november-2028">Tuesday, November 7, 2028</time></th><td><time datetime="2028-12-05">Tuesday, December 5, 2028</time></td></tr>
<tr data-day="2030-06-18"><th scope="row"><time datetime="2030-05-21" data-key="may-2030">Tuesday, May 21, 2030</time></th><td><time datetime="2030-06-18" data-key="may-runoff-2030">Tuesday, June 18, 2030</time></td></tr>
</tbody></table>
<p>An office can come up sooner if someone leaves early. Macon's state lawmakers and U.S. House members are elected every two years, next on the May and November 2028 dates. We couldn't confirm when the soil and water conservation supervisor is next elected.</p>
<p class="quiet">Sources: county ballots for <a href="https://www.maconbibb.us/wp-content/uploads/2024/04/2024-05-21-Non-partisan-General-Composite-Sample-Ballot-4-23-update-2.pdf">May 2024</a>, <a href="https://www.maconbibb.us/wp-content/uploads/2025/11/Official-and-Complete-Summary-Report-Nov-5-2024-General-Election.pdf">November 2024</a> and <a href="https://www.maconbibb.us/wp-content/uploads/2026/04/2026NP-General-Sample-ballot.pdf">May 2026</a>; <a href="https://www.maconbibb.us/wp-content/uploads/2026/01/AsPdf2026-ELECTIONS-LIST-OF-RACES-ON-THE-BALLOT-CALENDAR-revisedxlsx.pdf">county list of 2026 races</a>; <a href="https://law.onecle.com/georgia/title-21/21-2-150.html">state primary date rule</a>; <a href="https://my.lwv.org/sites/default/files/lwvgovernmentdirectory25-27_websml.pdf">League of Women Voters directory</a></p></section>
<section class="tax"><h2>Where to vote</h2>
<p><strong>On election day,</strong> vote at your assigned polling place. Look it up on the state's <a href="https://mvp.sos.ga.gov">My Voter Page</a>, where you can also check your registration.</p>
<p><strong>During early voting,</strong> you can use any early voting site in the county. In 2026 these were the Board of Elections office at the Macon Mall, the Elaine Lucas Senior Center and Theron Ussery Park. A fourth site, in south Bibb, was approved for 2027.</p>
<p><strong>Questions?</strong> Call the Board of Elections at <a href="tel:+14786216622">478-621-6622</a>, or visit 3661 Eisenhower Parkway, Suite MB101.</p>
<p class="quiet">Sources: <a href="https://www.maconbibb.us/board-of-elections/contact-us/">Board of Elections</a>, <a href="https://maconchamber.com/2026/08/25/bibb-elections-board-2027/">new early voting site</a></p></section>
<section class="tax"><h2>Later in 2027</h2>
<p>Special elections could still be called to fill an empty seat or ask voters a question. If one is, these are the remaining dates:</p>
<table class="dates"><thead><tr><th scope="col">Possible date</th><th scope="col">Register by</th></tr></thead><tbody>
<tr data-day="2027-06-15"><th scope="row"><time datetime="2027-06-15">Tuesday, June 15</time></th><td>May 17</td></tr>
<tr data-day="2027-09-21"><th scope="row"><time datetime="2027-09-21">Tuesday, September 21</time></th><td>August 23</td></tr>
<tr data-day="2027-11-02"><th scope="row"><time datetime="2027-11-02">Tuesday, November 2</time></th><td>October 4</td></tr>
</tbody></table>
<p>The mayor has also proposed a separate one-cent tax called LIFT. State lawmakers would have to allow a vote on it first, so it has no date.</p>
<p class="quiet">Sources: <a href="https://www.cobbcounty.gov/elections/voting/elections-calendar">2027 dates, as listed by Cobb County</a>, <a href="https://macon-newsroom.com/29622/news/2027-preview-pt-2-garbage-bills-boosting-business-mall-changes-hands-tax-votes-crosswalks-napier-heights-revival/">LIFT proposal (The Macon Newsroom)</a></p></section>""", []),
 "about": ("About the data", "Where the information on this site comes from, and what is missing.", """
<h1>About the data</h1>
<div class="prose">
<h2>Crime map: waiting on official data</h2>
<p>This site doesn't have a map of thefts and violent crimes yet. We found no current official source for them: the newest crime report on the Bibb County Sheriff's Office website is from June 2024. A map built from news reports would miss most thefts and could make neighborhoods look safer or more dangerous than they are. Until official data is available, crime stories are under <a href="index.html#crime">Crime and safety</a>.</p>
<h2>Headlines</h2>
<p>Headlines come from each outlet's public feed, checked again when you visit if the last check was more than about 10 minutes ago. Each has a short excerpt and a link to the original. Stories that appear to cover the same event are grouped automatically, so mistakes are possible. Stories stay for two weeks.</p>
<div id="outlets"></div>
<p>The Telegraph and Macon Newsroom aren't included because we couldn't read their feeds.</p>
<h2>Meetings</h2>
<p>Agendas and minutes come from the <a href="https://maconbibbcoga.portal.civicclerk.com">county's meeting portal</a>. Summaries marked “AI summary” were written by AI from those documents and may contain mistakes. Check the official record before relying on one.</p>
<h2>Contracts</h2>
<p>Names, amounts and purposes are pulled automatically from agenda wording. A contract is marked approved only when readable minutes show the same name and amount in a vote that passed. Some minutes are posted as scanned images, which can't be checked this way.</p>
<h2>Crashes</h2>
<p>Crash records come from the <a href="https://gdot.aashtowaresafety.net/crash-data-dashboard">Georgia Department of Transportation's crash dashboard</a>. They cover crashes reported by law enforcement, and locations are approximate.</p>
<h2>Taxes</h2>
<p>Rates on the <a href="taxes.html">Taxes page</a> were collected by hand from county and state documents and local news reports, each linked there. They were last checked January 1, 2027.</p>
<h2>Elections</h2>
<p>Dates on the <a href="elections.html">Elections page</a> were collected by hand from Board of Elections ballots and results, state election rules and the League of Women Voters. They were last checked January 1, 2027.</p>
<p class="quiet">Macon Daybook is an independent project. It isn't run by Macon-Bibb County or any news outlet listed here.</p>
</div>""", ["about"]),
}
NAV = [("index", "Today"), ("meetings", "Meetings"), ("contracts", "Contracts"), ("crashes", "Crashes"), ("taxes", "Taxes"), ("elections", "Elections"), ("about", "About")]
LEAFLET = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">',
           '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin="" defer></script>')

for page, (title, about, body, scripts) in PAGES.items():
    nav = "".join(f'<a href="{p}.html"{" aria-current=page" if p == page else ""}>{t}</a>' for p, t in NAV)
    noscript = "\n<noscript><p>This site needs JavaScript to show its data.</p></noscript>" if scripts[:1] else ""
    css, js = LEAFLET if page == "crashes" else ("", "")
    js += "".join(f'<script type="module" src="js/{s}.js"></script>' for s in scripts or ["common"])
    Path(__file__).with_name("site").joinpath(page + ".html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | {NAME}</title>
<meta name="theme-color" content="#ffffff">
<meta name="description" content="{about}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='%23141414'/><path d='M7 24V8l9 10 9-10v16' fill='none' stroke='white' stroke-width='4'/></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..700&family=Libre+Franklin:wght@400..700&display=swap">
{css}<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><div class="wrap"><a class="name" href="index.html">{NAME}</a><p id="date"></p><nav aria-label="Main">{nav}</nav></div></header>
<main id="main" class="wrap">{body}{noscript}
</main>
<footer><div class="wrap"><p>Public information about Macon, Georgia, in one place. <a href="about.html">Where it comes from</a></p></div></footer>
{js}
</body>
</html>
""", encoding="utf-8")
print("Wrote", len(PAGES), "pages")
