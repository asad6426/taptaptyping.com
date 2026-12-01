"""
Original English lesson content for the TapTapTyping English QWERTY course.

All text here was written for TapTapTyping. Editorial status: drafted, not yet
reviewed by a human editor. Keyboard assumptions: US QWERTY layout.
"""

# Words used by generated drills. Every word is a common, standard English word.
# Restricted-key lessons pick only the words whose letters have all been taught.
WORDS = """
a able about above act add ads after again age ago aid air alas all also always am an and animal answer any
apple are area arm around art as ash ask asks at away back bad bag ball bank base be bear beat bed been before
began begin being bell best better big bird black blue boat body book both box boy bread break bring brown
build bus but buy by cake call came can car card care carry case cat catch chair change city class clean clear
close cloud coat cold color come cook cool copy corn could country cover cow cup cut dad dads dance dark dash
day dear deep desk dial did dinner dish do does dog door down draw dream dress drink drive dry duck dug each
ear early earth east easy eat egg end enough even evening ever every eye face fact fall falls family far farm
fast father fear feel feet few field file fill find fine fire first fish five flag flash flask flat floor
flower fly follow food foot for form found four free fresh fried friend from front fruit full fun fur game
garden gas gate gave get gift girl give glad glass go goal gold good got grass great green ground group grow
had hair half hall hand happy hard has hash hat have he head hear heart heat help her here hide high hill him
his hold home hope horse hot hour house how hug hurt idea if in into is island it its jar job join jug jump just
keep key kid kids kind king kitchen knew know lad lads lake land large lash last late laugh lead learn leave
left leg less let letter lid life light like line lion list listen little live long look lot loud love low
made mail make man many map mark market may me meal mean meet milk mind miss money moon more morning most mother
move much music must my name near need never new next nice night nine no noon north nose not note nothing now
number of off office often oil old on once one only open or other our out over page paint paper park part party
pass past pay pen people pick picture piece place plan plant play please point pool poor post pull push put
quick quiet quite rain ran read ready real red rest rice rich ride right ring river road rock room round rug
rule run rush sad safe said sail salad salt same sand sat save saw say school sea seat see seed sell send set
seven shall she ship shop short should show side sign simple sing sir sister sit six sky sleep slow small smile
snow so soft some son song soon sound soup south speak spell spend spring stand star start stay step still stop
store story street strong study such sugar summer sun sure swim table tail take talk tall tea teach team tell
ten test than thank that the their them then there these they thing think this those three time tiny to today
together told too took top town toy train tree trip true try turn two under until up us use very visit voice
wait walk wall want warm was wash watch water way we wear week well went were west what when where which while
white who why wide will win wind window winter wish with without woman word work world write year yellow yes
yet you young your
""".split()

# Frequency bands for word fluency. Chosen by the editor as common everyday words.
BANDS = {
    1: "the and to of a in is it you that he was for on are as with his they at be this have from or one had by word but not what all were we when your can said there use an each which she do how their if will up other about out many then them these so some her would make like him into time has look two more write go see".split(),
    2: "number no way could people my than first water been call who oil its now find long down day did get come made may part over new sound take only little work know place year live me back give most very after thing our just name good sentence man think say great where help through much before line right too mean old any same tell boy follow came want show also around form three small set put end does".split(),
    3: "another well large must big even such because turn here why ask went men read need land different home us move try kind hand picture again change off play spell air away animal house point page letter mother answer found study still learn should world high every near add food between own below country plant last school father keep tree never start city earth eye light thought head under story saw left few while".split(),
    4: "along might close something seem next hard open example begin life always those both paper together got group often run important until children side feet car mile night walk white sea began grow took river four carry state once book hear stop without second later miss idea enough eat face watch far really almost let above girl sometimes mountain cut young talk soon list song being leave family".split(),
}

# Phrases for E3, lowercase and without punctuation, because those come in E4.
E3_PHRASES = {
    "E3-01": ("we can see the river from here", "it is time to go home now"),
    "E3-02": ("my friend made a new list for the day", "the old man said there was more to find"),
    "E3-03": ("the animal ran under the big tree", "we need to learn the answer at school"),
    "E3-04": ("the children walk along the river at night", "my family often eats together after work"),
    "E3-05": ("she thinks the shop on the hill is cheap", "they share the chair with each other"),
    "E3-06": ("ten green plants stand in the garden", "her brother read another story to us"),
    "E3-07": ("we were reading and singing quietly", "the teacher smiled and slowly turned around"),
    "E3-08": ("the little puppy will need a good dinner", "keep the green apple in the small bowl"),
    "E3-09": ("everybody remembers the beautiful afternoon", "the important question was difficult to answer"),
    "E3-10": ("the girl and the boy both fix their bikes", "dish towels hang by the window to dry"),
    "E3-11": ("we walk to work and come back by bus", "a warm cup of tea helps on a cold day"),
    "E3-12": ("the family planted three young trees last spring", "people often learn more when they practice a little each day"),
}

# E4 sentence accuracy. Each lesson: guided, mixed, application, mini_check, review.
# Punctuation is used only after the lesson that introduces it.
E4 = {
    "E4-01": dict(
        title="Capital letters and full stops", new=["sentence capital", "."],
        guided="The sun is up. We walk to school. It is a warm day.",
        mixed="My friend has a red bike. She rides it to the park. I take the bus.",
        application="Our class starts at nine. The teacher writes a plan on the board. We read the plan and begin our work. The room is quiet and calm.",
        mini_check="Dad cooks rice for dinner. The kitchen smells good. We set the table.",
        review="Start each sentence with a capital. End it with a full stop."),
    "E4-02": dict(
        title="Commas in lists and pauses", new=[","],
        guided="We need eggs, milk, and bread. Red, blue, and green are bright.",
        mixed="After lunch, we went outside. The air was cool, fresh, and clean.",
        application="On Monday, Rina visited the market. She bought rice, onions, and fish. Later, she cooked a simple meal for her family.",
        mini_check="Before the test, Amir slept well. He felt calm, ready, and awake.",
        review="Use a comma between items in a list, and after a short opening phrase."),
    "E4-03": dict(
        title="Apostrophes", new=["'"],
        guided="It's late. Don't run. We're nearly there. That's Sam's coat.",
        mixed="I can't find my keys. They're not in Mina's bag, and they aren't on the desk.",
        application="Today's lesson is short. You'll type a few sentences, and it's fine to slow down. Your teacher's advice is simple. Aim for accuracy first.",
        mini_check="We've finished the plan. Let's check the team's notes before we leave.",
        review="An apostrophe joins words like don't, or shows that something belongs to someone."),
    "E4-04": dict(
        title="Question marks", new=["?"],
        guided="Where is the station? Is it far? Can we walk there?",
        mixed="Did you eat lunch? Yes, I had soup. Would you like some tea?",
        application="The new student looked around. Where should she sit? Who could help her? A friendly girl smiled and pointed to an empty chair. Was it free? It was.",
        mini_check="What time does the shop open? Is it open on Friday?",
        review="End a direct question with a question mark."),
    "E4-05": dict(
        title="Exclamation marks", new=["!"],
        guided="Watch out! The floor is wet. Well done! You finished.",
        mixed="What a lovely garden! Did you plant these flowers yourself?",
        application="The match was close. With one minute left, our team scored! Everyone cheered. What a game it was!",
        mini_check="Hurry up! The bus is here. Thank you for waiting!",
        review="Use an exclamation mark for strong feeling. One is enough."),
    "E4-06": dict(
        title="Quotation marks", new=['"'],
        guided='She said, "Good morning." He replied, "Hello."',
        mixed='"Is the library open?" asked Tom. "Yes, until six," said the guard.',
        application='My grandmother often says, "Small steps every day add up." I think of her words when practice feels slow. "Keep going," I tell myself.',
        mini_check='"Please close the door," said the nurse. "It is cold outside."',
        review='Put the exact words someone says inside quotation marks.'),
    "E4-07": dict(
        title="Colons", new=[":"],
        guided="Bring three things: a pen, a notebook, and water.",
        mixed="The rule is simple: check your work before you send it.",
        application="Here is the plan for Saturday: meet at the gate, walk to the lake, and eat lunch under the trees. Remember one thing: bring a hat.",
        mini_check="The shop sells two items: fresh bread and hot tea.",
        review="A colon can introduce a list or an explanation."),
    "E4-08": dict(
        title="Semicolons", new=[";"],
        guided="It rained all day; we stayed inside.",
        mixed="The bus was late; however, we still arrived on time.",
        application="Some people type fast; others type carefully. Both skills matter; accuracy comes first, and speed grows with practice.",
        mini_check="The room was quiet; everyone was reading.",
        review="A semicolon joins two closely related sentences."),
    "E4-09": dict(
        title="Hyphens", new=["-"],
        guided="a well-known song, a two-day trip, a part-time job",
        mixed="My brother-in-law works a full-time job at a well-run shop.",
        application="Our sister-in-law planned a three-hour picnic. The kids played a long, fun game of tag in the sun-warmed grass.",
        mini_check="She has a part-time role and a well-paid side project.",
        review="A hyphen joins words that work together as one idea."),
    "E4-10": dict(
        title="Mixed punctuation", new=[],
        guided='Wait! Did you lock the door? "Yes," said Ana, "it\'s locked."',
        mixed="Remember: check the date; check the time; then press send.",
        application='The market was busy. "Two kilos of rice, please," said Mr Khan. The seller smiled: "Anything else?" He shook his head. "That\'s all, thank you!"',
        mini_check='Is the report ready? Not yet; I\'ll finish it today. "Great!" said Lee.',
        review="Read the whole sentence first, then type each mark in its place."),
    "E4-11": dict(
        title="Short paragraphs with care", new=[],
        guided="Good typing starts with calm hands. Keep your eyes on the text, not the keys.",
        mixed="Every day, Nadia practises for five minutes. She doesn't rush; she aims for clean, careful work.",
        application="Last year, Omar could barely type a short message. He practised a little every evening. At first, progress was slow. Now he writes emails with ease, and he's proud of his steady work.",
        mini_check="A clear message saves time. Check names, dates, and numbers before you send it.",
        review="If you make a mistake, pause, fix it, and continue at a steady pace."),
    "E4-12": dict(
        title="Sentence accuracy checkpoint", new=[],
        guided="The lights went out. Nobody moved. Then someone laughed, and we all relaxed.",
        mixed='"Could you help me?" asked the visitor. "Of course," said Rita. "Where are you going?"',
        application="The festival began at dusk: lanterns glowed, drums played, and children danced. It's a night people remember; the whole town joins in, young and old.",
        mini_check="Is everything ready? Almost: we still need chairs, cups, and a table-cloth.",
        review="Checkpoint passed? Next, you will learn the number row."),
}

# E5 numbers and symbols: contextual texts, written to use only taught symbols.
E5 = {
    "E5-01": dict(title="Number row: 1 to 5", new=list("12345"),
        application="We need 2 pens, 3 books, and 5 sheets of paper.",
        mini_check="Room 14 is on floor 2. Bus 35 stops at gate 1.",
        review="Keep your fingers anchored on the home row when you reach up."),
    "E5-02": dict(title="Number row: 6 to 0", new=list("67890"),
        application="The hall seats 980 people. Doors open at 7 and close at 10.",
        mini_check="Flight 609 leaves from gate 8. Seats 46 and 47 are free.",
        review="Return to the home row after each number."),
    "E5-03": dict(title="Numbers in sentences", new=[],
        application="Our team sold 125 tickets on Monday and 340 on Tuesday. That is 465 in two days.",
        mini_check="The library has 2,500 books and 18 computers. It opened in 1998.",
        review="Type numbers digit by digit; accuracy matters more than speed."),
    "E5-04": dict(title="Dates and times", new=["/"],
        application="The meeting is on 12/05/2026 at 10:30. Please arrive by 10:15.",
        mini_check="Train times: 06:45, 09:20, and 17:55. The last one is on 31/12.",
        review="Check every digit in a date or time before you continue."),
    "E5-05": dict(title="Money, percentages and #", new=["$", "%", "&", "#"],
        application="The jacket costs $45, but today it is 20% off. Tea & cake cost $6.",
        mini_check="Prices rose by 3% this year. A book now costs $12 & a pen costs $2.",
        review="Hold Shift with the opposite hand when you type a symbol."),
    "E5-06": dict(title="Email-style addresses", new=["@", "_"],
        application="Write to help@example.com or sales_team@example.org for support.",
        mini_check="My work address is first.last@example.net and my username is green_leaf_7.",
        review="Example addresses use example.com, which is reserved for examples."),
    "E5-07": dict(title="Brackets and slashes", new=["(", ")", "[", "]"],
        application="Bring your ID (passport or card) and the form [page 2]. Answer yes/no.",
        mini_check="The guide (2nd edition) lists 3 routes [north, east, and south].",
        review="Type opening and closing brackets as a pair, then check them."),
    "E5-08": dict(title="Numbers and symbols checkpoint", new=[],
        application="Order #4521 (2 items) ships on 09/11 at 14:00. Total: $38.50, a 10% saving. Questions? Email orders@example.com.",
        mini_check="Room [B12] holds 30 people & opens at 08:30. Booking ref: rb_2026/15.",
        review="Checkpoint passed? Next comes real-world typing."),
}

# E6 real-world typing. Names and addresses are fictional; addresses use example domains.
E6 = {
    "E6-01": dict(title="Short messages",
        guided="Hi Sara, running 10 minutes late. See you soon!",
        mixed="Thanks for the notes. Can we talk at 3? I'll call you.",
        application="Hi team, the shop opens late tomorrow because of a delivery. Please arrive at 10:00 instead of 9:00. Thanks!",
        mini_check="Got it, thanks. I'll bring the keys and lock up at 6.",
        review="Keep messages short and check names and times."),
    "E6-02": dict(title="Writing a short email",
        guided="Dear Mr Rahman,\nThank you for your quick reply.",
        mixed="Hello Ms Lee,\nI am writing to confirm our meeting on Thursday at 2:00 pm.",
        application="Dear Ms Akter,\nThank you for sending the schedule. I have checked the dates and everything looks correct. I will share it with the team today.\nKind regards,\nNabil",
        mini_check="Hi Tom,\nCould you send the updated price list by Friday? Thanks in advance.\nBest wishes,\nAnika",
        review="Use a greeting, one clear purpose, and a polite close."),
    "E6-03": dict(title="Notes and to-do lists",
        guided="To do:\n- call the bank\n- buy printer paper\n- send invoice #88",
        mixed="Notes, 4 June:\n- room booked for 2 hours\n- bring laptop & charger",
        application="Weekly tasks:\n- Monday: update the sales sheet\n- Wednesday: check stock levels\n- Friday: send the summary to the manager",
        mini_check="Shopping list:\n- rice (5 kg)\n- lentils\n- 2 bars of soap",
        review="Line breaks matter in lists. Press Enter at the end of each line."),
    "E6-04": dict(title="Forms and addresses",
        guided="Name: Laila Haque\nCity: Sylhet\nPostcode: 3100",
        mixed="Address: House 12, Road 5, Green Avenue\nPhone: 0123-456-789",
        application="Full name: Karim Ahmed\nDate of birth: 14/02/1995\nEmail: karim.ahmed@example.com\nAddress: Flat 3B, 22 Lake Road, Khulna 9100",
        mini_check="Company: Blue River Traders\nContact: Mina Das\nEmail: mina@example.org",
        review="Copy every letter and digit exactly. Forms need precision."),
    "E6-05": dict(title="Clear instructions",
        guided="1. Switch on the printer.\n2. Load the paper.\n3. Press Start.",
        mixed="To reset your password, open Settings, choose Account, and select Reset.",
        application="How to clean the screen:\n1. Turn the monitor off.\n2. Wipe it gently with a soft, dry cloth.\n3. Never spray liquid directly onto the screen.",
        mini_check="Before you leave, turn off the lights, close the windows, and lock the door.",
        review="Number steps in order and keep each step short."),
    "E6-06": dict(title="Customer replies",
        guided="Thank you for your message. We are sorry for the delay.",
        mixed="Your order #2391 has been shipped and should arrive within 3 days.",
        application="Dear customer,\nThank you for contacting us. We have checked your account and refunded $15 to your card. The money should appear within 5 working days. Please let us know if you need anything else.",
        mini_check="We are happy to help. Could you share your order number so we can check?",
        review="Be polite, specific, and helpful."),
    "E6-07": dict(title="Meeting summaries",
        guided="Meeting: Planning\nDate: 03/03\nPresent: Asha, Ben, Chen",
        mixed="Decision: launch the new menu on 1 April. Owner: Ben.",
        application="Summary of today's meeting:\n- The budget was approved.\n- Asha will contact the printer by Tuesday.\n- Next meeting: 10 March at 11:00.",
        mini_check="Action items: Chen updates the website; Asha books the hall.",
        review="Summaries list decisions, owners, and dates."),
    "E6-08": dict(title="Short report paragraphs",
        guided="Sales rose by 8% in May compared with April.",
        mixed="Most customers visited on weekends, especially between 4 and 7 pm.",
        application="In the first quarter, the shop served 1,240 customers. Weekend sales were strongest, and online orders grew steadily. Next quarter, we plan to extend opening hours on Fridays and review stock more often.",
        mini_check="Staff training finished on time, and customer complaints fell by a third.",
        review="State the fact, give a number, and explain what it means."),
    "E6-09": dict(title="Data entry",
        guided="ID 1042 | Rina Paul | Accounts | 2019",
        mixed="ID 1043 | Jamal Uddin | Sales | 2021",
        application="ID 2001 | Farid Hasan | Support | 0171-555-0101\nID 2002 | Lina Chowdhury | Design | 0171-555-0102\nID 2003 | Omar Faruk | Finance | 0171-555-0103",
        mini_check="SKU 88-120 | Blue notebook | qty 40 | $2.75",
        review="In data entry, one wrong digit is a real error. Check before you move on."),
    "E6-10": dict(title="Proofreading and correction",
        guided="Type the corrected sentence: The meeting is on Monday at nine.",
        mixed="Type it correctly: Please send the file to the whole team today.",
        application="Read each line, then type the corrected version.\nThe report is due on Friday.\nOur office is closed on public holidays.\nPlease check your spelling before sending.",
        mini_check="Type the corrected sentence: Their train arrives at the station at noon.",
        review="Slow down when you correct. Fixing a mistake is part of good typing."),
    "E6-11": dict(title="Optional: simple code-style text", optional=True,
        guided="total = price * quantity",
        mixed='if score >= 95:\n    print("Passed")',
        application='def greet(name):\n    return "Hello, " + name\n\nprint(greet("Rina"))',
        mini_check="items = [1, 2, 3]\ncount = len(items)",
        review="Code needs exact spacing and symbols. This lesson is optional."),
    "E6-12": dict(title="Real-world typing checkpoint",
        guided="Hi Ravi, the delivery is confirmed for 15/08 at 9:30. Thanks!",
        mixed="Dear Ms Begum,\nPlease find the signed form attached.\nRegards,\nTanvir",
        application="Notice: The office will close at 3:00 pm on Thursday for staff training. Urgent requests can be sent to help@example.com. Normal hours resume on Friday at 9:00 am. Thank you for your patience.",
        mini_check="Order summary: 3 chairs ($45 each) and 1 table ($120). Total: $255.",
        review="Checkpoint passed? Next, build steady speed in E7."),
}

# E7 speed and consistency. These passages are practice text, not assessment passages.
E7 = {
    "E7-01": dict(title="Steady rhythm", seconds=None,
        texts=["Type at an even pace, like walking rather than running. A steady rhythm keeps errors low and makes speed easier to build.",
               "Let each key take about the same time. If a word is hard, keep the rhythm and do not rush the easy words after it."]),
    "E7-02": dict(title="One-minute practice", seconds=60,
        texts=["The morning market opens before sunrise. Farmers arrive with baskets of greens, fresh fish, and warm bread. Buyers move between the stalls, compare prices, and chat with friends. By eight o'clock, the busiest hour has passed, and the street grows calm again. Sellers count their money, pack the empty baskets, and plan for the next day.",
               "A good desk setup helps you type comfortably. Keep the screen at eye level and the keyboard close. Rest your feet flat on the floor and relax your shoulders. Take short breaks to stretch your hands and look away from the screen."]),
    "E7-03": dict(title="Accuracy under time", seconds=60,
        texts=["Speed means little if the text is full of errors. In this exercise, aim for at least 97% accuracy. Slow down a little whenever you notice your fingers rushing ahead of your eyes, and keep a calm, steady pace until the timer ends.",
               "When you check your results, look at accuracy first. Then compare your speed with your last attempt at the same length. Small, steady gains are a good sign."]),
    "E7-04": dict(title="Two-minute practice", seconds=120,
        texts=["Rivers have shaped towns for thousands of years. People settled near water because it gave them fish, fertile land, and an easy way to travel. Boats carried rice, cloth, and news from one village to the next. Today many rivers are crossed by long bridges, yet boats still carry goods along their quiet stretches. In the rainy season, the water rises, and families who live nearby watch the banks closely. When the floods pass, the soil they leave behind helps the next crop grow. Life beside a river is busy, beautiful, and sometimes hard."]),
    "E7-05": dict(title="Burst and recover", seconds=None,
        texts=["Sprint: the quick team packed the boxes fast.\nRecover: now type slowly and check each letter.",
               "Sprint: many people walk home after work.\nRecover: breathe, relax your hands, and keep going."]),
    "E7-06": dict(title="Three-minute practice", seconds=180,
        texts=["Learning a new skill rarely happens in a straight line. Some days your fingers feel quick and sure; other days every word seems to fight back. Both kinds of day are normal. What matters is the habit of returning to practice, even for a few minutes. Over weeks, those short sessions add up. You begin to notice that common words flow without thought, that your hands find the right keys on their own, and that you can look at the screen instead of the keyboard. At that point, typing stops being a task you think about and becomes a tool you simply use. Keep your practice short, regular, and focused on accuracy, and let speed follow."]),
    "E7-07": dict(title="Mock work-style typing check", seconds=180,
        texts=["Subject: Updated delivery schedule\nDear colleagues,\nFrom next Monday, deliveries to the north warehouse will arrive between 7:00 and 9:00 am instead of the afternoon. Please plan staff shifts accordingly. Orders placed after 4:00 pm will be packed the following morning. If a customer asks about delays, explain the new timetable and offer the tracking link. Thank you for helping the change go smoothly.\nBest regards,\nOperations team"]),
}
