"""One-off: the December 2026 audit of the whole collection. Already applied; kept as a record.
Every edit asserts the text it expects, so a second run fails instead of double-applying."""
import json, re, sys
sys.path.insert(0, ".")
from recipe import load, save, one
from timeblock import fmt
R = load(); why = {}
def g(n):
    h = [r for r in R if r["name"] == n]
    if len(h) != 1: h = [r for r in R if r["name"].startswith(n)]
    assert len(h) == 1, (n, len(h)); return h[0]
def rep(n, field, *pairs):
    r = g(n)
    for a, b in pairs:
        assert r[field].count(a) == 1, (n, field, a, r[field].count(a)); r[field] = r[field].replace(a, b)
def log(n, t): why.setdefault(g(n)["name"], []).append(t)
def fix(n, a, b, t=None):
    rep(n, "ingredients", (a, b)); log(n, t or "%s -> %s" % (a.strip().replace("\n", " / "), b.strip().replace("\n", " / ")))
def opt(n, text, delta=0, none=False):
    o = g(n)["claude_opt"]; o.update(changes=text, delta_min=delta, none=none); o["pass"] = "audit 2026-12-21"

# ---- 1. wrong weights: the converter had matched the wrong ingredient word
W = "weight corrected"
for n, a, b in [
 ("Broccoli Soup with Cheddar Cheese--Bon", "(1.9 kg) chicken stock", "(1.6 kg) chicken stock"),
 ("Wagshal’s Boeuf Bourguignon", "2 cups (576 g) no-salt", "2 cups (480 g) no-salt"),
 ("Riso Al Forno", "1 tablespoon (18 g) olive oil", "1 tablespoon (14 g) olive oil"),
 ("Chili Verde", "3 tablespoons (29 g) corn or safflower", "3 tablespoons (41 g) corn or safflower"),
 ("Chili Verde", "(11 g) chopped fresh coriander", "(5.8 g) chopped fresh coriander"),
 ("Marinated Chicken Fingers", "(22 g) coarsely chopped coriander", "(12 g) coarsely chopped coriander"),
 ("Janice Okun's", "4 cups (616 g) peanut", "4 cups (872 g) peanut"),
 ("Fish Tacos", "1 tablespoon (6.9 g) canned chipotle", "1 tablespoon (15 g) canned chipotle"),
 ("Fresh Crab Nachos", "3 tablespoons (21 g) minced fresh jal", "3 tablespoons (27 g) minced fresh jal"),
 ("Omelet for Two", "1 tablespoon (6.9 g) minced jal", "1 tablespoon (9 g) minced jal"),
 ("Outdoor Burgers", "2 T. (14 g) finely chopped green", "2 T. (19 g) finely chopped green"),
 ("Hawaiian Chicken Salad", "1/2 c. (80 g) sliced green onion", "1/2 c. (50 g) sliced green onion"),
 ("Perfect Pad Thai", "½ cup (80 g) thinly sliced green onion", "½ cup (50 g) thinly sliced green onion"),
 ("Spicy Thai Coconut", "½ cup (80 g) green onion strips", "½ cup (50 g) green onion strips"),
 ("Barbecue Sauce for Pulled", "3 t. (16 g) powdered mustard", "3 t. (6.6 g) powdered mustard"),
 ("Key Lime Pie", "2 tablespoons (25 g) confectioner's", "2 tablespoons (14 g) confectioner's"),
 ("Rice Krispie Treats", "6 c. (1.1 kg) Rice", "6 c. (160 g) Rice"),
 ("Party Mix", "2 c. (308 g) Corn Chex", "2 c. (62 g) Corn Chex"),
 ("Party Mix", "2 c. (370 g) Rice Chex", "2 c. (60 g) Rice Chex"),
 ("Saffron Risotto with", "(200-100 g) Arborio", "(300 g) Arborio"),
 ("My Favorite Challah", "(1-1 kg) all-purpose", "(960 g-1 kg) all-purpose"),
 ("Red-Braised Pork (Dunlop)", "2 tbsp (23 g) Shaoxing", "2 tbsp (30 g) Shaoxing"),
 ("Chili a la Franey", "3 cups (786 g) tomatoes", "3 cups (735 g) tomatoes"),
 ("Chocolate Banana Bread Pudding", "6 cups (1.5 kg) (1.4 kilograms)", "6 cups (1.4 kilograms)"),
 ("Rosemary Focaccia Sheet", "divided/ 5.2 grams extra", "divided/ 36 grams extra"),
 ("Toscakage", "150 g flour (⅔ cup)", "150 g flour (1¼ cups)"),
]: fix(n, a, b)

# ---- 2. broken or garbled lines
fix("Janice Okun's", "4 cup (240 g) finely chopped parsley", "1/4 cup (15 g) finely chopped parsley", "dressing parsley read '4 cup (240 g)': a lost '1/'; now 1/4 cup (15 g)")
fix("Janice Okun's", "white vinegar Blue-cheese dressing (see recipe)", "white vinegar\nBlue-cheese dressing (see recipe)", "two run-together lines split")
fix("Lemon Bars", "1/2 confectioners sugar", "1/2 c. (56 g) confectioners sugar", "'1/2' and '1/4 confectioners sugar' had lost their 'c.'; restored as cups") if False else None
r = [x for x in R if x["name"] == "Lemon Bars"][0]
for a, b in [("1/2 confectioners sugar", "1/2 c. (56 g) confectioners sugar"), ("1/4 confectioners sugar for", "1/4 c. (28 g) confectioners sugar for")]:
    assert r["ingredients"].count(a) == 1; r["ingredients"] = r["ingredients"].replace(a, b)
log("Lemon Bars", "'1/2' and '1/4 confectioners sugar' had lost their unit; read as cups, the standard crust ratio")
fix("Zucchini Gratin (Richard", "I pound zucchini", "1 pound (454 g) zucchini")
fix("Home-Style Pork Carnitas", "(124 g) cup orange juice", "(124 g) orange juice", "stray word 'cup' removed")
r = g("Chocolate Chunk Cookies"); r["ingredients"], k = re.subn(r"\(70 grams\) milk\s*\n\s*chocolate, chopped", "(70 grams) milk chocolate, chopped", r["ingredients"]); assert k == 1
rep("Chocolate Chunk Cookies", "directions", ("heat the oven to** 350 degrees F**.", "heat the oven to 350 degrees F."))
log("Chocolate Chunk Cookies", "'milk' and 'chocolate, chopped' were one ingredient split over two lines; rejoined")
r = g("Marinated Chicken Fingers"); r["ingredients"], k = re.subn(r"sliced into\s*\n\s*1/4-inch-wide strips", "sliced into 1/4-inch-wide strips", r["ingredients"]); assert k == 1
r = [x for x in R if x["name"] == "Meatballs"][0]; r["ingredients"], k = re.subn(r"or pressed\s*\n\s*through a garlic press", "or pressed through a garlic press", r["ingredients"]); assert k == 1
r = g("Popeye Drops"); r["ingredients"], k = re.subn(r"cooked\s*\n\s*and drained", "cooked and drained", r["ingredients"]); assert k == 1
r = [x for x in R if x["name"] == "Caesar Salad"][0]; r["ingredients"], k = re.subn(r"garlic, grated Kosher salt and pepper", "garlic, grated\nKosher salt and pepper", r["ingredients"]); assert k == 1
r["ingredients"] = r["ingredients"].replace("servinga", "serving")
r = g("Flour and Corn Tortillas"); r["ingredients"], k = re.subn(r"TEASPOON BAKING POWDER\s*\n\s*1/3\s*\n\s*CUP SHORTENING MELTED", "BAKING POWDER (the amount is missing from this copy)\n1/3 CUP (68 g) SHORTENING, MELTED", r["ingredients"]); assert k == 1
r["ingredients"] = re.sub(r"\n\s*KITCHEN ESSENTIALS.*$", "", r["ingredients"], flags=re.S)
log("Flour and Corn Tortillas", "scrambled lines sorted out: the 1/3 cup belongs to the shortening, and the baking powder amount was lost when the page was copied. Not guessed at; check the original page")
rep("Foolproof Pan Pizza", "directions", ("65°F/18°C deg;F", "65°F/18°C"))
r = g("Red Wine Sangria"); r["directions"] = re.sub(r"\s*My Private Notes\s*Add a Note\s*$", "", r["directions"])
r = g("Southwestern Black Bean Salad"); r["directions"], k = re.subn(r"\s*America's Test Kitchen is a 2,500.*$", "", r["directions"], flags=re.S); assert k == 1
rep("Lemon-Stuffed Grilled", "directions", ("Instructions Checklist\n\n", "")) if "Instructions Checklist\n\n" in g("Lemon-Stuffed Grilled")["directions"] else None
for n in ("Janice Okun's", "Heston's"): g(n)["directions"] = g(n)["directions"].replace("**", "")
g("Best Key Lime Pie Bars")["servings"] = "16 bars"; g("Classic Panzanella")["servings"] = "Serves 6"

r = g("Corn Muffin Recipe - Ina")
r["ingredients"] = "\n".join(["3 cups (360 g) all-purpose flour", "1 cup (200 g) sugar", "1 cup (138 g) medium cornmeal", "2 tablespoons (24 g) baking powder",
  "1 1/2 teaspoons (9.0 g) salt", "1 1/2 cups (366 g) whole milk", "1/2 pound (227 g) unsalted butter, melted and cooled", "2 extra-large eggs"])
r["directions"] = "\n\n".join(["Heat the oven to 350°F. Line a 12-cup muffin pan with paper liners.", "In a stand mixer with the paddle, combine the flour, sugar, cornmeal, baking powder and salt.",
  "In a separate bowl, whisk the milk, melted butter and eggs.", "With the mixer on its lowest speed, pour the wet ingredients into the dry and stop as soon as they are just blended.",
  "Spoon into the liners, filling each one to the top. Bake about 30 minutes, until the tops are crisp and a toothpick comes out clean. Cool slightly, then lift out of the pan."])
r["source"] = "Ina Garten, foodnetwork.com"; r["source_url"] = "https://www.foodnetwork.com/recipes/ina-garten/corn-muffins-recipe-1948484"; r["servings"] = "12 muffins"
r["notes"] = "Data fix (Dec 2026): this entry was fragments of a Google results page. Re-entered from Ina Garten's Corn Muffins on Food Network, checked against the copy on food.com; the method is paraphrased.\n\nWeights note: the source just says \"salt\", taken here as table salt at 6 g per teaspoon. By volume in Diamond Crystal that is about 1 tablespoon."
r["timing"].update(total_min=45, total=fmt(45), source="est", active_min=12, active=fmt(12), active_est=True)
opt("Corn Muffin Recipe - Ina", "Nothing worth changing. Fill the cups right to the top as written; that is what gives these their crowned, crisp tops.", 0, True)

# one shrimp recipe, not two on one card: Robert asked for "just one"
r = g("Grilled Marinated Shrimp Skewers"); head, rev = r["directions"].split("--- 2026 REVISION")
steps = rev[rev.index("1. Thaw overnight"):].strip()
orig_i, orig_m = r["ingredients"].strip(), head.strip()
r["ingredients"] = "\n".join(["1 pound (454 g) large shrimp (21-25 per pound), peeled and deveined", "Dry brine:", "1/2 tsp (3.0 g) salt (halve it if the bag lists salt or sodium tripolyphosphate)", "1/4 tsp (1.2 g) baking soda",
  "Seasoned oil:", "3 Tbsp (40 g) olive oil", "1 tsp (1.1 g) dried oregano", "1/2 tsp (1.1 g) paprika (smoked is better)", "1/2 tsp (1.4 g) garlic powder", "1/4 tsp (0.6 g) black pepper", "1 tsp (2 g) lemon zest",
  "Finish:", "1 clove (5 g) garlic, minced", "2 Tbsp (30 g) lemon juice", "2 Tbsp (8 g) chopped fresh parsley", "Lemon wedges", "Avocado oil, for the grates", "8 skewers (4 pairs), metal or soaked wood"])
r["directions"] = steps
r["notes"] += "\n\nThis is the September 2026 revision, still untested. For 700 g of shrimp multiply everything by 1.5 and use 6 pairs of skewers. The card used to carry two versions; the original 2025 one is kept only here, because its lemon juice in the marinade cures the surface and turns it chalky.\n\nOriginal 2025 ingredients: " + "; ".join(l.strip() for l in orig_i.splitlines() if l.strip()) + ".\n\nOriginal 2025 method: " + re.sub(r"\s+", " ", orig_m)
opt("Grilled Marinated Shrimp Skewers", "Nothing worth changing before a first test. Dry brine, oil-bloomed spices, acid only after the grill, and a 120°F pull are the right order for shrimp.", 0, True)

# ---- 3. true duplicates merged (same source page)
r = g("Simmered Smoked Links"); r["notes"] = (r["notes"].rstrip() + "\n\nMerged Dec 2026: 'Simmered Smoked Sausages' was a second card for this same recipe, with 14 oz packages instead of 16 oz.").strip()
R.remove(g("Simmered Smoked Sausages"))
r = g("Rugbrod Rye Bread — Food Geek (second transcription)")
r["notes"] = re.sub(r"\n*Data fix \(Sept 2026\): the title was a truncated.*$", "", r["notes"], flags=re.S).rstrip() + "\n\nMerged Dec 2026: the family's shorter card for this same page used one levain (125 g starter at 100% hydration, 150 g rye flour, 350 g water), a sunflower, pumpkin and flax soaker, and a flat 350°F bake: 75 minutes in the pan, then 15 minutes out of it."
R.remove(g("Rugbrod Rye Bread—Food Geek")); r["name"] = "Rugbrod Rye Bread—Food Geek"

# ---- 4. the family's own dated notes were filed under "Further notes", which the print card leaves out
def surface(n, start, whole=True):
    r = g(n); ps = re.split(r"\n\s*\n", r["notes"].replace("\r\n", "\n").strip())
    hit = [p for p in ps if p.strip().startswith(start)]; assert len(hit) == 1, (n, len(hit))
    r["notes"] = "\n\n".join(p for p in ps if p is not hit[0]); old = r["description"]
    r["description"] = (old.rstrip() + "\n\n" if old.strip() else "") + hit[0].strip(); assert r["description"].startswith(old.rstrip())
for n, s in [("Bran Muffins", "2/8/23"), ("Creamed Onions", "Boiler onions"), ("Crusty Baked Shells", "1/13/21"), ("Meatballs with Any Meat", "6/22"),
             ("Shrimp Scampi with Orzo", "2/22/25"), ("Southwestern Crustless Quiche", "2/12/2025"), ("Chocolate Teepees", "I usually make"), ("Popovers", "Try baking at 450")]: surface(n, s)

# ---- 5. suggestions that were stale, wrong, or talking about the database
opt("Foolproof Pan Pizza", "Nothing worth changing. Current house settings: half a recipe for a 12-inch pan (2025 note) and 6 oz (170 g) mozzarella per 10¼-inch pan (RM 12/26, replacing the 5 oz in RM 3/13).", 0, True)
opt("Red-Braised Pork (Dunlop)", "Nothing worth changing. The salt was misprinted as 3.4 tsp and is now 3/4 tsp; taste before adding any more, since the soy concentrates as the stock reduces.", 0, True)
opt("Apple Pie", "Cook the filling down to a syrup before it goes in (fixes the gap and the runny slices). Start at 425°F on the lowest rack, on a sheet pan preheated with the oven, then drop to 375°F. Foil the edge after 20 minutes.", 15)
opt("Porchetta Pork Chops", "Your 11/30 note found it: 165°F is too far. Pull at 140°F and rest 5 minutes to reach 145°F, the USDA mark for whole pork; the recipe's own 135°F is under it. Probe away from the stuffed pocket.")
opt("Nancy Silverton’s Basic Focaccia", "This is the dough only: it stops before topping and baking. To finish, dimple, oil and salt it, then bake at 450°F until deep golden and 200-205°F inside, roughly 20-25 minutes. That step is Claude's, not Silverton's.")
opt("Panettone Iginio Massari", "Your 12/25 loaves overproofed overnight. Time the second rise to end while you are awake: bake as soon as the dome is level with the mold edge, whatever the clock says; then bake to 201°F inside and hang upside down.")
opt("Swiss Chard Ravioli", "The recipe gives no sauce. The Post tested it with plain sage butter: brown 4 T. (57 g) butter with a dozen sage leaves while the ravioli boil, and squeeze the cooked chard very dry so the pasta doesn't go soggy.", 3)
opt("RO-TEL Cheese Dip", "Nothing worth changing. The two-ingredient method is sound; leave the liquid in the tomatoes, which keeps the melted cheese smooth.", 0, True)
opt("Roast Chicken With Mustard Vinaigrette", "Use a thermometer instead of 'juices run clear': pull when the breast reads 160°F and the thigh 175°F.")
opt("Roasted Brussels Sprouts with Garlic", "Buy by weight: a pint here means about 1 pound (450 g). Give the sprouts a full 3-4 minutes cut side down before stirring so they brown.")
opt("White Sauce", "Nothing worth changing. For a thin, medium or thick sauce the three ratios on the card are the standard ones.", 0, True)
opt("Zucchini Gratin (Richard Olney)", "Nothing worth changing. Your 8/22 note already settled the one question: bake at 425°F, not 450°F.", 0, True)
opt("Rugbrod Danish Rye Bread", "Start at 465°F for 10 minutes, then drop to 355°F and bake to 208°F inside, as the Food Geek version in this collection does; this one bakes flat at 350°F.")
opt("Rugbrod Rye Bread—Food Geek", "Nothing worth changing. The hot start, the two starter options and the 208°F finish are all in the method.", 0, True)
opt("Lemon-Stuffed Grilled Branzino", "Your 6/2020 note found this mild: seasoning on the skin never reaches the flesh. Salt the fish inside and out at least 20 minutes before grilling, a passive wait.")
opt("Snickerdoodles", "Swap the margarine 1:1 for butter; well-reviewed versions are all butter, and it is most of what you taste in a snickerdoodle.")
opt("Roux", "Weigh the flour: Keller means equal weights, and 1/2 cup plus 3 tablespoons at the usual 120 g per cup is only about 82 g against 114 g of butter. Use 114 g.")
opt("Brownie Nut Pie", "Use 1 t. (4 g) vanilla. The card's own bracketed note suspects the tablespoon is a slip, and it is three times the usual amount for this much batter.")
opt("Baked Cod with Crunchy", "When you use tilapia, as your note says you often do, start checking at 10-12 minutes rather than the full 15; the fillets are thinner.", -3)
opt("How To Properly Cook A Scallop", "Nothing worth changing. Your 2/22 note confirms the method: oil first, butter when you turn them.", 0, True)
opt("Pumpkin Pie", "Nothing worth changing. The knife test belongs near the edge, not the center, which should still jiggle.", 0, True)
opt("Saffron Risotto with", "Nothing worth changing. Three dated notes call it great as written.", 0, True)
opt("Sous Vide Pork Chops Porchetta", "Nothing wrong with 145°F. Sear in the cast iron instead of broiling for a faster, more even crust.", -3)
opt("Toscakage", "Line the springform's bottom and sides with parchment; the hot caramel topping tends to leak through the seam. Use the 9-inch pan, per your 7/21 note.")
opt("Cauliflower Soup", "Nothing worth changing. Adding the cauliflower in two stages and finishing with browned butter is what makes this version.", 0, True)
opt("Roasted Butternut Squash Soup", "Roast the squash cut side down for faster browning and less water, which gives a thicker soup. Your 9/15 note covers the seasoning: salt and cider vinegar.", -10)
opt("Chicken Cutlets in Cornmeal Stuffing", "No bake time is recorded at 375°F: expect 150°F in roughly 20-25 minutes for whole breasts, 12-15 for tenderloins, so check early. Rest 5 minutes before cutting; 150°F is safe only if the meat holds there about 3 minutes.")
# "nothing to change" notes that were still shown as suggestions
for n in ["Avocado Egg Salad Toast","Banana Cake (adapted for muffins)","Buckwheat Pancakes","Cherry Jelly","Chicken Divan","Chocolate Teepees","Chocolate Trifle","Cold Fondue","Cold Green Beans with Blue Cheese","Colonial Gingerbread","Congo Bars",
  "Cranberry Jelly","Creamy Horseradish Sauce","Cucumber Dill Rounds","Custard--5 Minute","Gazpacho Shooters","Glazed Carrots","Hawaiian Chicken Salad","Homestyle Macaroni and Cheese","Hot Chocolate","Ice Cream Dessert","Jiffy Potato Casserole","Lavosh",
  "Lemon Cake","Luscious Sponge Cake","Margarita","Mushroom Quiche","Mustard Chicken Salad with Tarragon Ina","Orange Phyllo Dough Cake (Portokalopita)","Orange Whip","Peanut Butter Cookies","Playdough","Pork Sausage Jim Lahey","Roasted Asparagus with Mustard Vinaigrette",
  "Salami Rolls","Seven Layer Fiesta Dip","Sondagsrafler Waffles--Norwegian","Soubrette","Sourdough Pizza Dough For Ooni","Southwestern Crustless Quiche","Spam Cracker Spread","Swedish Nuts","Taco Salad","The Silver Palate’s Chicken Marbella","Tortilla Pie","Trifle","Vinaigrette",
  "Butterscotch Pudding","Saffron Chicken Thighs","Thomas Keller Egg Yolk Pasta For Two","Triple-Cooked Chips"]:
    o = [x for x in R if x["name"] == n]; assert len(o) == 1, n
    o = o[0]["claude_opt"]; assert not o.get("delta_min"), n; o["none"] = True

# ---- 6. times: waiting overnight is never in the total; cooking is never "start ahead"
def t(n, total=None, hands=None, ahead=0):
    x = [r for r in R if r["name"] == n]; x = x[0]["timing"] if x else g(n)["timing"]
    if total is not None: x["total_min"] = total; x["total"] = fmt(total); x["source"] = "est"
    if hands is not None: x["active_min"] = hands; x["active"] = fmt(hands); x["active_est"] = True
    x.pop("unattended_min", None); x.pop("unattended", None)
    if ahead is None: x.pop("ahead_label", None); x.pop("ahead", None)
    elif ahead: x["ahead_label"] = ahead
t("Foolproof Pan Pizza", 150, None, "8-24 h rise"); t("Authentic Greek Tzatziki", 10, None, "overnight drain")
t("Jim Lahey's No Knead Pizza Dough", 10, None, "18 h rise"); t("Red Wine Sangria--Bobby Flay", 10, None, "24 h chill")
t("Sourdough No-Knead Bread", 185, 15, "10-24 h rise"); t("Sourdough Naan", 160, 40, "16 h rise"); t("Slow-Roasted Turkey", 660, 60, "1-2 days air-dry")
t("Sous Vide Barbecue Pulled Pork", 150, 45, "18-24 h sous vide"); t("Key Lime Pie", 150); t("Red Beans and Rice", 150); t("Skillet-Roasted Chicken & Potatoes", 105, 25, "4-12 h marinade")
t("Tuscan Grilled Cornish Hens", 75, None, "4 h+ marinade"); t("Tarte Tatin", 175, 50, None); t("Rosemary Focaccia Sheet", 420, None, None); t("Sourdough Pizza Dough For Ooni", 240, 35, "levain the night before")
t("Herbed Cheese and Cracker Bits", 8, None, "24 h chill"); t("Lahey Stecca", None, None, "10-18 h rise"); t("No-Knead Bread", None, None, "12 h+ rise"); t("Mark Furstenberg's White Bread", None, None, "6-10 h rise")
t("Thomas Keller Egg Yolk Pasta For Two", None, None, "12-24 h rest"); t("Einkorn Risotto with Fresh Herbs", None, None, "overnight soak"); t("Chicago Single-Crust Deep Dish Pizza", None, None, "overnight rise")
t("Tuscan White Bean Soup—Ina", None, None, "overnight soak"); t("Dry-Brined Turkey", None, None, "2 days dry brine"); t("Spatchcocked Turkey", None, None, "2 days dry brine"); t("Char Siu", None, None, "overnight marinade")
t("Sourdough Pancake or Waffle Batter", None, None, "overnight sponge"); t("Panettone Iginio Massari", None, None, "2 days dough, then 3-4 days rest")
for n in ["Beer Meat Balls","Crockpot Rosemary Pork and Mushrooms with Shallots","Simmered Smoked Links","Pork Shoulder Ragu","The Best Italian-American Tomato Sauce","Southwestern Crustless Quiche","Chicken-Tarragon Pot Pie",
          "Fish Tacos with Creamy Chipotle Cabbage Slaw","Fruit Galette","Grilled Herb Shrimp—Ina","Strawberry Jam","Chinese Smashed Cucumbers With Sesame Oil And Garlic","Roast Chicken With Mustard Vinaigrette","A Simple Sourdough Focaccia","Grilled Marinated Shrimp Skewers"]: t(n, None, None, None)
for n in ["Chocolate Chunk Cookies","Flour Bakery Chocolate Chip Cookies","Flour Peanut Butter Cookies"]: t(n, None, None, "overnight chill")
t("Oatmeal Raisin Cookies", 50, None, "overnight chill")
for n, h in [("A Simple Sourdough Focaccia", 30), ("Asian Grilled Salmon", 20), ("Beautiful Burger Buns", 30), ("Caesar Salad", 15), ("Chocolate Truffles Ina", 35), ("Fish Tacos with Creamy Chipotle Cabbage Slaw", 40), ("Grilled Shrimp with Garlic and Lemon", 30),
             ("Julia Child's Reine De Saba", 45), ("Lemon Cake", 20), ("Potato Salad", 20), ("Small Batch Strawberry Jam", 25), ("Zucchini Gratin (Richard Olney)", 25)]: t(n, None, h)
t("Zucchini Gratin (Richard Olney)", 60)

# ---- 7. misfiled: the first category decides the section, the family's own stays as the second
for n, c in [("All-Purpose California Beef Rub","Sauces & Condiments"),("Barbecue Sauce for Pulled Pork","Sauces & Condiments"),("Creamy Horseradish Sauce","Sauces & Condiments"),("New Mexico Green Chile Sauce","Sauces & Condiments"),
             ("New York-Style Pizza Sauce","Sauces & Condiments"),("Cranberry Jelly","Sauces & Condiments"),("Basic Dough for Fresh Egg Pasta","Basics"),("Fresh Pasta For Two","Basics"),("Thomas Keller Egg Yolk Pasta For Two","Basics"),
             ("Filet Mignon — Carryover Temperature Log","Basics"),("Sourdough Naan","Bread"),("Rosemary Focaccia Sheet","Bread"),("Corn Bread","Bread"),("Trifle","Desserts"),("Snickerdoodles","Cookies"),("Toll House Cookies","Cookies"),
             ("Easy Coleslaw Dressing","Dressings"),("Mexican Street Corn Salad (Esquites)","Vegetables"),("Indian Spiced Peas","Vegetables"),("Blueberry Muffins","Breakfast"),("Banana Cake (adapted for muffins)","Breakfast")]:
    x = [r for r in R if r["name"] == n]; assert len(x) == 1, n; x = x[0]
    x["categories"] = [c] + [k for k in x["categories"] if k != c]

# ---- 8. tags for the phone page's two new filters
def tag(name, L):
    for n in L:
        x = [r for r in R if r["name"] == n]; assert len(x) == 1, n
        x[0].setdefault("tags", []); x[0]["tags"].append(name)
tag("regular", ["Saffron Chicken Thighs","Red-Cooked Pork Belly (Hongshao Rou)","Bow Ties with Sausage, Tomatoes and Cream","Chicken Sour Cream Enchiladas","Beef Kabobs--California","Beef Stroganoff","Shakshuka with Feta","Spatchcocked Turkey","Foolproof Pan Pizza",
  "Jim Lahey's No Knead Pizza Dough","New York-Style Pizza Sauce","Chicago Single-Crust Deep Dish Pizza","Potatoes Anna","Triple-Cooked Chips","Guacamole","Hawaiian Chicken Salad","Almond Cheese Egg Casserole","Model Bakery English Muffins","Banana Cake (adapted for muffins)",
  "Overnight White Bread","Apple Pie","Flour Bakery Chocolate Chip Cookies","Chicken Cutlets in Cornmeal Stuffing"])
tag("george", ["Hamburgers","Oklahoma Onion Burgers","Outdoor Burgers","Pepper Steak","Simple Steak Au Poivre","Chicken Cutlets in Cornmeal Stuffing","Homestyle Macaroni and Cheese","Fettuccine Alfredo — Elaine’s","Cacio E Pepe (Spaghetti with Black Pepper and Pecorino Romano)",
  "Meatballs with Any Meat","Italian Meatballs","Meat Loaf with Parsley and Tomato","Foolproof Pan Pizza","Classic Cheese Fondue","Slow-Roasted Beef Tenderloin","Whole Roasted New York Strip Loin","Rib Roast Beef Recipe--from The Prime Choice--the one we use","Grilled or Oven-Roasted Santa Maria Tri-Tip",
  "Glazed Carrots","Sous Vide Glazed Carrots","Quick-Pickled Cucumbers With Rice Vinegar","Fluffy Mashed Potatoes","Potatoes Anna","Triple-Cooked Chips","Parmesan Chive Smashed Potatoes","Oven-Roasted Rosemary Potatoes","Popovers","Light and Fluffy Pancakes",
  "Aldi Complete Pancake Mix, Modified for the Griddle","Sean Brock's Buttermilk Biscuits"])

for n, L in why.items():
    r = g(n); r["notes"] = ((r["notes"] or "").rstrip() + "\n\nData fix (Dec 2026 audit): " + "; ".join(L) + ".").strip()
save(R); print("saved", len(R))
