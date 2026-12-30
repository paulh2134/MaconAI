import unittest
from collector import contracts

R = "A Resolution Of The Macon-Bibb County Commission "
X = R + "Authorizing The Mayor To Execute "
CASES = [  # (agenda wording, company, dollars, amount label)
    (X + "An Agreement With Max Compacx, LLC For On-Site Solid Waste Compaction Services At The Macon-Bibb County Convenience Centers, At A Cost Of Up To $165,672.00 Per Year, To Be Paid From The Solid Waste Fund;", "Max Compacx, LLC", 165672, "up to $165,672 per year"),
    (X + "A Professional Services Agreement, In The Amount Of $30,000.00, With Civic Partners For The Provision Of Program Services, To Be Paid From Grant Funds", "Civic Partners", 30000, "$30,000"),
    (X + "An Independent Contractor Agreement With Macon Area Habitat For Humanity, Inc., For The Construction Of Two Homes, In The Amount Of $345,767.00,", "Macon Area Habitat for Humanity, Inc.", 345767, "$345,767"),
    (R + "Authorizing The Issuance Of A Purchase Order For Computers And Hardware Equipment From Dell Marketing, LP In The Amount Of $104,400.00, Payable From The I.T. Department Budget", "Dell Marketing, LP", 104400, "$104,400"),
    (R + "Authorizing The Issuance Of A Purchase Order, In The Amount Of $300,000.00, To Liberty Disposal, Inc., For Services Related To The Disposal Of Waste, To Be Paid From The Fund", "Liberty Disposal, Inc.", 300000, "$300,000"),
    (R + "Authorizing The Issuance Of A Purchase Order In The Amount Of $160,812.27 To SHI International Corp. For The Annual Renewal Of Azure", "SHI International Corp.", 160812.27, "$160,812"),
    (R + "To Approve A Change Order, In The Amount Of $16,000.00, To The Purchase Order For Smith Law And Consulting Group, To Provide Contract Attorney Consulting Services, To Be Paid From The General Fund", "Smith Law and Consulting Group", 16000, "$16,000"),
    (R + "Authorizing The Execution Of An Agreement Between The Bibb Judicial Circuit District Attorney’s Office And Cynthia Adams For The Provision Of Contract Attorney Services, In An Annual Amount Of $84,000.00, To Be Paid From The General Fund", "Cynthia Adams", 84000, "$84,000 per year"),
    (R + "Designating Mauldin & Jenkins, Llc As The Official External Auditor For Fiscal Years 2026-2028; Authorizing The Mayor To Execute A Professional Services Agreement For The Audit, In The Amount Of $160,000.00 For Fy 2026", "Mauldin & Jenkins, LLC", 160000, "$160,000"),
    (X + "A Renewal Amendment To The Radio Systems Maintenance Agreement With Williams Communications, Inc., In The Amount Of $26,218.54 Per Month For A Total Contract Price Of $314,622.58,", "Williams Communications, Inc.", 314622.58, "$314,623"),
    (X + "All Future Component Change Orders To The Construction Manager-At-Risk Agreement With Barton Malow Builders LLC For The Macon Arena Project, Payable From 2026 Arena Bond Proceeds, Not To Exceed A Total Amount Of $324,000,000.00", "Barton Malow Builders LLC", 324000000, "up to $324,000,000"),
    (X + "A Professional Services Agreement With John J. Carter II, In The Amount Of $3,150.00 Per Month, For A Term Of Up To Two Years, For Legal Services", "John J. Carter II", 3150, "$3,150 per month"),
    (R + "Authorizing The Mayor To Enter Into An Independent Contractor Agreement With Playsouth, LLC, D/B/A Play South Playground Creators In The Amount Of Ninety-Eight Thousand, Two Hundred Ninety-Five Dollars And Twenty Cents ($98,295.20), For A Play Structure", "Playsouth, LLC, D/B/A Play South Playground Creators", 98295.20, "$98,295"),
    (X + "A Professional Services Agreement For Urban Design Planning Services With Urban Design Associates, Ltd., For The Pleasant Hill Plan, In An Amount Not To Exceed $500,000.00,", "Urban Design Associates, Ltd.", 500000, "up to $500,000"),
    (X + "Independent Contractor Agreement For As-Needed Storm Debris Monitoring Services With Tetra Tech, Inc., At And Thompson Consulting Services, LLC, At The Hourly Rates Specified Herein", "Tetra Tech, Inc., and Thompson Consulting Services, LLC", None, "not stated in agenda"),
    (X + "Purchase Agreement With North America Fire Equipment Company, Inc. (“NAFECO”), In The Amount Of $208,530.00, For Gear", "North America Fire Equipment Company, Inc.", 208530, "$208,530"),
    (X + "An Independent Contractor Agreement With Mcleroy, Inc., For Streetscape Improvement Services, In The Amount Of $884,424.38", "McLeroy, Inc.", 884424.38, "$884,424"),
    (X + "A Professional Services Agreement With BTBB, Inc. For Architectural Services, In The Amount Of 6% Of The Cost Of Construction, To Be Determined At A Later Date, Plus $12,000.00 For Digital Mapping Services", "BTBB, Inc.", None, "6% of construction cost, plus $12,000"),
    (X + "A Construction Manager-At-Risk Agreement With Warren Associates, Inc. For The Renovation Of The Courthouse, For A Pre- Construction Cost Of $7,500.00", "Warren Associates, Inc.", 7500, "$7,500 for pre-construction"),
]


class Parse(unittest.TestCase):
    def test_company_and_amount(self):
        for text, vendor, amount, label in CASES:
            with self.subTest(vendor=vendor):
                c = contracts.parse(text)
                self.assertIsNotNone(c)
                self.assertEqual((c["vendor"], c["amount"], c["amount_label"]), (vendor, amount, label))

    def test_non_contracts_are_ignored(self):
        for t in [
            R + "Authorizing The Acceptance Of A Juvenile Justice Incentive Grant, In The Amount Of $365,114.00, Awarded To The Court",
            "An Ordinance Of The Macon-Bibb County Commission To Authorize A Budget Transfer, In The Amount Of $25,000.00, For The Purpose Of Paying Contract Labor Expenses",
            "Neighborhood Food Mart located at 4719 Northside Drive, Macon, GA Legal recommends approval",
            R + "Authorizing The Mayor Sign Such Documents As Are Necessary To Purchase Two Parcels Of Real Estate"]:
            with self.subTest(t=t[:60]):
                self.assertIsNone(contracts.parse(t))

    def test_types(self):
        kind = lambda t: contracts.parse(X + t)["type"]
        self.assertEqual(kind("An Agreement With Acme, LLC For Paving"), "company")
        self.assertEqual(kind("An Agreement With The Salvation Army, Inc., Granting Funding, In The Amount Of $5.00"), "nonprofit")
        self.assertEqual(kind("An Agreement With The Georgia Department Of Transportation For Value Engineering"), "government")

    def test_purpose_says_what_it_is_for(self):
        self.assertEqual(contracts.parse(CASES[0][0])["purpose"], "On-Site Solid Waste Compaction Services at the Macon-Bibb County Convenience Centers")

    def test_purpose_skips_boilerplate(self):
        for words, purpose in [
            ("With John J. Carter II, In The Amount Of $3,150.00 Per Month, For A Term Of Up To Two Years, For Legal Services In Dependency Proceedings", "Legal Services in Dependency Proceedings"),
            ("For As-Needed Storm Debris Monitoring Services With Tetra Tech, Inc., At The Hourly Rates Specified Herein, For A Period Of Up To Five Years;", "As-Needed Storm Debris Monitoring Services"),
            ("With Acme, LLC For The Macon Arena Project, Payable From Bonds, Not To Exceed A Total Amount Of $324,000,000.00", "Macon Arena Project"),
            ("With Acme, Inc., In The Amount Of $26,218.54 Per Month For A Total Contract Price Of $314,622.58,", ""),
            ("With Piedmont Medicine For Up To Five Years; Authorizing The Execution Of An Addendum To Such Agreement For The Purpose Of Establishing An On-Site Clinic To Be Paid From The Fund", "Establishing an On-Site Clinic"),
            ("With Acme, LLC In The Amount Of $5.00; And For Other Lawful Purposes", "")]:
            with self.subTest(words=words[:50]):
                self.assertEqual(contracts.parse(X + "An Agreement " + words)["purpose"], purpose)

    def test_an_unnamed_firm_or_a_county_department_is_not_a_vendor(self):
        self.assertIsNone(contracts.parse("Authorizing The Execution of a Professional Services Agreement with an Architectural Firm for the Design of an Arena"))
        self.assertIsNone(contracts.parse(R + "Designating The Code Enforcement Department As A Public Safety Department"))
        self.assertIsNone(contracts.parse(R + "Designating And Approving A Public Roadway At Or Near Interstate 16; Authorizing Coordination With The Authority"))

    def test_same_company_spelled_differently_shares_a_key(self):
        self.assertEqual(contracts.key("McLeroy, Inc."), contracts.key("Mcleroy, Inc"))
        self.assertEqual(contracts.key("Professional Paving Services, Llc"), contracts.key("Professional Paving Services, LLC"))


CONSENT = ("7. Consent Agenda On motion of Commissioner Bronson, seconded by Commissioner Wilder and carried unanimously, the Consent Agenda, "
           "Items A through R were approved with the exception of item B that was tabled in the Pre-Commission meeting. "
           "a. An Agreement With Acme, LLC For Paving, In The Amount Of $10,000.00 b. An Agreement With Beta, Inc. For Roofs, In The Amount Of $20,000.00")
SINGLE = ("On motion of Commissioner Bronson, seconded by Commissioner Hulett and carried unanimously, the Resolution Authorizing An Agreement "
          "With Acme, LLC For Paving, In The Amount Of $10,000.00 was approved. "
          "On motion of Commissioner Howell, seconded by Commissioner Bailey, an Agreement With Beta, Inc. In The Amount Of $20,000.00 was denied.")


class Vote(unittest.TestCase):
    acme = dict(vendor="Acme, LLC", amount=10000)
    beta = dict(vendor="Beta, Inc.", amount=20000)

    def test_consent_agenda_approval(self):
        self.assertEqual(contracts.vote(self.acme, CONSENT), "approved")

    def test_item_pulled_from_consent_agenda_is_not_called_approved(self):
        self.assertEqual(contracts.vote(self.beta, CONSENT), "unconfirmed")

    def test_individual_votes(self):
        self.assertEqual(contracts.vote(self.acme, SINGLE), "approved")
        self.assertEqual(contracts.vote(self.beta, SINGLE), "unconfirmed")

    def test_company_missing_from_minutes(self):
        self.assertEqual(contracts.vote(dict(vendor="Gamma LLC", amount=1), CONSENT), "unconfirmed")

    def test_different_amount_is_not_a_match(self):
        self.assertEqual(contracts.vote(dict(vendor="Acme, LLC", amount=99999), CONSENT), "unconfirmed")

    def test_amount_written_without_a_comma(self):
        self.assertEqual(contracts.vote(self.acme, CONSENT.replace("$10,000.00", "$10000.00")), "approved")

    def test_separate_vote_in_the_middle_of_the_consent_list(self):
        text = ("7. Consent Agenda On motion of A, seconded by B and carried unanimously, the Consent Agenda A through C with the exception of Item B were approved. "
                "a. Something b. An Agreement With Beta, Inc. In The Amount Of $20,000.00 On motion of C, seconded by D and failed, the Agreement With Beta, Inc. was denied. "
                "c. An Agreement With Acme, LLC For Paving, In The Amount Of $10,000.00 8. Public Comments on Non Agenda Items")
        self.assertEqual(contracts.vote(self.acme, text), "approved")
        self.assertEqual(contracts.vote(self.beta, text), "unconfirmed")

    def test_no_minutes(self):
        self.assertEqual(contracts.vote(self.acme, None), "unconfirmed")


if __name__ == "__main__":
    unittest.main()
