"""
Reusable practice banks and separate assessment passages. All text is original.
English: editor review pending. Bangla: native-speaker review pending.
Assessment passages must never be reused as practice text.
"""

EN_SENTENCE_SETS = [
    ("easy", "home", ["The cat sleeps on the warm rug.", "We eat dinner at seven.", "My bag is by the door.", "The lamp is on.", "Her shoes are red."]),
    ("easy", "school", ["The bell rings at eight.", "Our teacher reads a story.", "I sharpen my pencil.", "We sit in a circle.", "The map shows our town."]),
    ("easy", "weather", ["It is cold this morning.", "Clouds cover the hills.", "The wind is strong today.", "Rain falls on the roof.", "The sun comes out at noon."]),
    ("easy", "food", ["I like hot soup.", "She cuts the bread.", "The tea is too sweet.", "We share a mango.", "He washes the plates."]),
    ("medium", "travel", ["Our train leaves from platform two.", "Please keep your ticket until the end of the trip.", "The road winds through green fields.", "We stopped for tea at a small village.", "The driver waited while we took photos."]),
    ("medium", "work", ["The meeting starts after lunch.", "Please send me the final version.", "Our team finished the task early.", "Check the dates before you print.", "She answered every email by noon."]),
    ("medium", "health", ["Drink water during the day.", "A short walk can clear your mind.", "Wash your hands before you eat.", "Rest your eyes after long screen use.", "Sleep helps the body recover."]),
    ("medium", "nature", ["Birds gather on the wires at dusk.", "The river is wide after the rains.", "Bees visit the mustard flowers.", "Tall palms line the old canal.", "Fireflies glow above the pond."]),
    ("medium", "shopping", ["The shop opens at ten.", "Is this jacket in a larger size?", "We paid at the front counter.", "The fruit stall sells fresh guavas.", "Keep the receipt in case you return it."]),
    ("hard", "technology", ["Restart the router if the connection drops.", "Strong passwords mix words, numbers, and symbols.", "Back up your files at least once a week.", "The update installs automatically overnight.", "Never share a code that arrives by text message."]),
    ("hard", "community", ["Volunteers cleaned the riverbank on Saturday morning.", "The library extended its hours during exam season.", "Neighbours organised a small book exchange.", "Local farmers sell vegetables at the weekly market.", "The new footbridge makes the school journey safer."]),
    ("hard", "reflection", ["Patience often achieves what force cannot.", "Mistakes are useful when we notice them.", "A calm mind makes careful decisions.", "Habits grow from small, repeated choices.", "Progress is easier to see when we look back."]),
]

EN_PARAGRAPHS = [
    ("easy", "Our street wakes up early. The baker opens his shop, and the smell of fresh bread fills the air. Children walk to school in small groups. By eight o'clock, the street is busy and loud."),
    ("easy", "Every Friday, my family cleans the house together. My brother sweeps the floor, my sister wipes the windows, and I water the plants. When we finish, we drink cold lemon water on the balcony."),
    ("medium", "A good notebook helps you remember what matters. Write the date at the top of each page. Keep your notes short, and underline anything you must do later. At the end of the week, read through them and cross out the tasks you have finished."),
    ("medium", "The small bookshop on the corner has survived for forty years. Its shelves are crowded, and the owner knows where every title sits. Students come for used textbooks, while older readers search for poetry. The shop is quiet, but it is rarely empty."),
    ("medium", "Saving money does not require a large income. Start by writing down what you spend for one month. You may notice small costs that add up quickly. Choose one of them to reduce, and move the money you save into a separate account."),
    ("hard", "Clear instructions save time for everyone. Before you write them, think about the reader: what do they already know, and what do they need to do next? Use short steps, number them in order, and test the steps yourself. If someone still feels confused, rewrite the step that caused the problem."),
    ("hard", "Many towns now plant trees along busy roads. The trees give shade, reduce dust, and make walking more pleasant. However, young trees need care during their first few summers. Local groups often adopt a stretch of road, water the saplings, and replace any that do not survive."),
    ("hard", "When a customer complains, the first step is to listen without interrupting. Repeat the problem in your own words so they know you understand. Then explain what you can do and when it will happen. Even if you cannot solve everything, a clear and honest reply usually earns trust."),
]

EN_PUNCT_NUMBER_SETS = [
    ("easy", "punctuation", "Yes, I'm ready. Are you? Great! Let's start."),
    ("medium", "punctuation", '"Where is the key?" asked Ana. "It\'s under the mat," said Joe.'),
    ("medium", "numbers", "Call 555-0142 between 9:00 and 17:30, Monday to Friday."),
    ("medium", "dates", "The course runs from 03/02/2027 to 28/04/2027, with a break on 15/03."),
    ("hard", "symbols", "Total: $1,249.99 (incl. 5% tax) & free delivery over $50."),
    ("hard", "mixed", "Ref #A-77 [urgent]: email support@example.com; reply within 24 hours!"),
]

EN_ASSESSMENTS = [
    ("placement", "short", "The garden behind our house is small, but it is full of life. Every morning, birds visit the guava tree, and in the afternoon, my grandmother sits in the shade with a cup of tea."),
    ("placement", "long", "Learning to type well is a little like learning to ride a bicycle. At first, you think about every movement, and progress feels slow. With regular practice, your hands begin to remember the way. One day you notice that you are thinking about your words, not the keys, and the skill has become your own."),
    ("final", "standard", "Every town has a story, and ours begins with the river. Long ago, traders stopped here to rest, buy food, and repair their boats. A market grew beside the landing, then a school, then a row of houses with tiled roofs. Today the river is quieter, but on festival days the banks fill with lights, music, and families who still gather where the town began."),
    ("final", "work", "Dear Mr Hossain,\nThank you for your interest in our printing service. As requested, I have attached a quote for 500 brochures (A5, full colour) at $0.42 each. Delivery takes 5 working days after you approve the final design. Please reply by 20 March if you would like to proceed.\nKind regards,\nFarah"),
]

BN_SENTENCE_SETS = [
    ("easy", "home", ["আমাদের বাড়িতে একটি ছোট বাগান আছে।", "মা সকালে চা বানান।", "বাবা খবরের কাগজ পড়েন।", "আমার ঘরের জানালা খোলা।", "বিড়ালটি রোদে ঘুমাচ্ছে।"]),
    ("easy", "school", ["সকাল আটটায় ঘণ্টা বাজে।", "শিক্ষক বোর্ডে লিখছেন।", "আমি খাতায় অঙ্ক কষি।", "টিফিনে আমরা মাঠে খেলি।", "ছুটির পর বাড়ি ফিরি।"]),
    ("easy", "weather", ["আজ আকাশ মেঘলা।", "দুপুরে খুব গরম পড়েছে।", "সন্ধ্যায় ঠান্ডা বাতাস বইছে।", "রাতে বৃষ্টি হতে পারে।", "সকালে ঘন কুয়াশা ছিল।"]),
    ("easy", "food", ["আমি গরম ভাত খেতে ভালোবাসি।", "আজ দুপুরে ইলিশ মাছ রান্না হয়েছে।", "বিকালে মুড়ি আর চা খাই।", "আমের মৌসুমে বাজার ভরে যায়।", "খাবার আগে হাত ধুয়ে নিন।"]),
    ("medium", "travel", ["ট্রেন ছাড়ার আগে টিকিট দেখে নিন।", "লঞ্চে নদীর হাওয়া খুব আরামদায়ক।", "পথে আমরা একটি ছোট বাজারে থামলাম।", "পাহাড়ি রাস্তায় গাড়ি ধীরে চলে।", "যাত্রার আগে ব্যাগ গুছিয়ে রাখুন।"]),
    ("medium", "work", ["সভা দুপুরের খাবারের পর শুরু হবে।", "চূড়ান্ত খসড়াটি আমাকে পাঠান।", "আমাদের দল নির্ধারিত সময়ের আগেই কাজ শেষ করেছে।", "ছাপানোর আগে তারিখগুলো মিলিয়ে নিন।", "তিনি দুপুরের মধ্যে সব ইমেইলের উত্তর দিয়েছেন।"]),
    ("medium", "health", ["দিনে পর্যাপ্ত পানি পান করুন।", "অল্প হাঁটলেও মন হালকা লাগে।", "দীর্ঘ সময় স্ক্রিনে তাকালে চোখকে বিশ্রাম দিন।", "ঘুম শরীরকে নতুন করে সতেজ করে।", "নিয়মিত হাত ধোয়ার অভ্যাস গড়ে তুলুন।"]),
    ("medium", "nature", ["সন্ধ্যায় পাখিরা নীড়ে ফেরে।", "বর্ষায় নদী অনেক চওড়া হয়ে যায়।", "সরিষা ফুলে মৌমাছি ঘুরে বেড়ায়।", "পুকুরপাড়ে জোনাকি জ্বলে।", "পুরোনো খালের ধারে সারি সারি তালগাছ।"]),
    ("medium", "shopping", ["দোকান সকাল দশটায় খোলে।", "এই জামাটি কি বড় মাপে আছে?", "আমরা সামনের কাউন্টারে টাকা দিলাম।", "ফলের দোকানে তাজা পেয়ারা পাওয়া যায়।", "রসিদটি যত্ন করে রেখে দিন।"]),
    ("hard", "technology", ["সংযোগ বিচ্ছিন্ন হলে রাউটার আবার চালু করুন।", "শক্তিশালী পাসওয়ার্ডে শব্দ, সংখ্যা ও চিহ্ন মেশানো থাকে।", "সপ্তাহে অন্তত একবার ফাইলের ব্যাকআপ রাখুন।", "হালনাগাদ রাতের বেলা নিজে থেকেই ইনস্টল হয়।", "খুদে বার্তায় আসা কোড কারও সঙ্গে ভাগ করবেন না।"]),
    ("hard", "community", ["শনিবার সকালে স্বেচ্ছাসেবকেরা নদীর পাড় পরিষ্কার করলেন।", "পরীক্ষার মৌসুমে পাঠাগার বেশি সময় খোলা থাকে।", "প্রতিবেশীরা মিলে একটি ছোট বই বিনিময় কেন্দ্র চালু করেছেন।", "স্থানীয় কৃষকেরা সাপ্তাহিক হাটে সবজি বিক্রি করেন।", "নতুন সেতুর কারণে স্কুলে যাওয়া নিরাপদ হয়েছে।"]),
    ("hard", "reflection", ["ধৈর্য অনেক সময় জোরের চেয়ে বেশি কাজ করে।", "ভুল চোখে পড়লে সেটিও শেখার সুযোগ।", "শান্ত মন সুচিন্তিত সিদ্ধান্ত নেয়।", "ছোট ছোট পুনরাবৃত্তি থেকেই অভ্যাস গড়ে ওঠে।", "পেছনে ফিরে তাকালে উন্নতি সহজে বোঝা যায়।"]),
]

BN_PARAGRAPHS = [
    ("easy", "আমাদের পাড়ার সকাল শুরু হয় খুব ভোরে। মুদি দোকানি দোকান খোলেন, আর চায়ের দোকানে চুলা জ্বলে ওঠে। শিশুরা দল বেঁধে স্কুলে যায়। আটটার মধ্যে পুরো পাড়া কোলাহলে ভরে যায়।"),
    ("easy", "প্রতি শুক্রবার আমরা সবাই মিলে ঘর পরিষ্কার করি। ভাই মেঝে ঝাড়ু দেয়, বোন জানালা মোছে, আর আমি গাছে পানি দিই। কাজ শেষে আমরা বারান্দায় বসে লেবুর শরবত খাই।"),
    ("medium", "একটি ভালো খাতা জরুরি কথা মনে রাখতে সাহায্য করে। প্রতিটি পাতার ওপরে তারিখ লিখুন। কথাগুলো সংক্ষেপে লিখুন, আর পরে যা করতে হবে তার নিচে দাগ দিন। সপ্তাহ শেষে খাতাটি একবার পড়ে শেষ হওয়া কাজগুলো কেটে দিন।"),
    ("medium", "মোড়ের ছোট বইয়ের দোকানটি চল্লিশ বছর ধরে টিকে আছে। তাকগুলো বইয়ে ঠাসা, আর মালিক জানেন কোন বই কোথায় আছে। ছাত্রছাত্রীরা পুরোনো পাঠ্যবই খুঁজতে আসে, আর প্রবীণ পাঠকেরা খোঁজেন কবিতার বই। দোকানটি নীরব, তবে কখনো খালি থাকে না।"),
    ("medium", "সঞ্চয়ের জন্য বড় আয় লাগে না। প্রথমে এক মাস ধরে খরচের হিসাব লিখে রাখুন। দেখবেন, ছোট ছোট খরচ মিলে অনেক টাকা হয়ে যায়। এর মধ্যে একটি খরচ কমানোর চেষ্টা করুন, আর বাঁচানো টাকা আলাদা করে রাখুন।"),
    ("hard", "স্পষ্ট নির্দেশনা সবার সময় বাঁচায়। নির্দেশনা লেখার আগে পাঠকের কথা ভাবুন: তিনি কী জানেন, আর এরপর তাঁকে কী করতে হবে? ধাপগুলো ছোট রাখুন, ক্রম অনুযায়ী নম্বর দিন, আর নিজে একবার মিলিয়ে দেখুন। কেউ বিভ্রান্ত হলে যে ধাপে সমস্যা হয়েছে, সেটি নতুন করে লিখুন।"),
    ("hard", "অনেক শহরে এখন ব্যস্ত সড়কের পাশে গাছ লাগানো হচ্ছে। গাছ ছায়া দেয়, ধুলাবালি কমায় এবং হাঁটাকে আরামদায়ক করে। তবে কচি গাছের প্রথম কয়েক বছর যত্নের প্রয়োজন হয়। স্থানীয় সংগঠনগুলো অনেক সময় রাস্তার একটি অংশের দায়িত্ব নেয়, চারায় পানি দেয় এবং মরে যাওয়া চারার জায়গায় নতুন চারা লাগায়।"),
    ("hard", "কোনো গ্রাহক অভিযোগ করলে প্রথম কাজ হলো মাঝপথে না থামিয়ে পুরো কথা শোনা। এরপর নিজের ভাষায় সমস্যাটি আবার বলুন, যাতে তিনি বোঝেন যে আপনি বিষয়টি ধরতে পেরেছেন। তারপর জানান আপনি কী করতে পারবেন এবং কখন। সব সমস্যার সমাধান সঙ্গে সঙ্গে না হলেও স্পষ্ট ও সৎ উত্তর সাধারণত আস্থা তৈরি করে।"),
]

BN_PUNCT_NUMBER_SETS = [
    ("easy", "punctuation", "হ্যাঁ, আমি প্রস্তুত। তুমি? চমৎকার! চলো শুরু করি।"),
    ("medium", "punctuation", '"চাবিটা কোথায়?" জিজ্ঞেস করল আনা। "পাপোশের নিচে," বলল জয়।'),
    ("medium", "bangla_digits", "অফিস খোলা থাকে রবিবার থেকে বৃহস্পতিবার, সকাল ৯টা থেকে বিকাল ৫টা পর্যন্ত।"),
    ("medium", "dates", "প্রশিক্ষণ চলবে ০৩/০২/২০২৭ থেকে ২৮/০৪/২০২৭ পর্যন্ত; ১৫/০৩ তারিখে বিরতি।"),
    ("hard", "mixed_digits", "মোট দাম ৳১,২৪৯.৫০ (৫% ভ্যাটসহ); অনলাইনে অর্ডার নম্বর 4521 দিয়ে খুঁজুন।"),
    ("hard", "mixed", "সূত্র নং ক-৭৭ [জরুরি]: support@example.com ঠিকানায় ২৪ ঘণ্টার মধ্যে উত্তর দিন!"),
]

BN_ASSESSMENTS = [
    ("placement", "short", "আমাদের বাড়ির পেছনে একটি ছোট বাগান আছে। প্রতিদিন সকালে পেয়ারা গাছে পাখিরা আসে, আর বিকালে দাদি ছায়ায় বসে চা খান।"),
    ("placement", "long", "ভালোভাবে টাইপ শেখা অনেকটা সাইকেল চালানো শেখার মতো। শুরুতে প্রতিটি নড়াচড়া নিয়ে ভাবতে হয়, তাই অগ্রগতি ধীর মনে হয়। নিয়মিত অনুশীলনে হাত পথ চিনে নেয়। একদিন দেখা যায়, আপনি কী লিখবেন তা নিয়ে ভাবছেন, কোন বোতাম চাপবেন তা নিয়ে নয়।"),
    ("final", "standard", "প্রতিটি শহরের একটি গল্প আছে, আর আমাদের শহরের গল্প শুরু হয় নদী থেকে। বহু আগে বণিকেরা এখানে নৌকা ভিড়িয়ে বিশ্রাম নিতেন, খাবার কিনতেন আর নৌকা মেরামত করতেন। ঘাটের পাশে বাজার গড়ে ওঠে, তারপর একটি বিদ্যালয়, তারপর টালির ছাদের সারি সারি বাড়ি। আজ নদী অনেক শান্ত, তবে উৎসবের দিনে তীর ভরে ওঠে আলো, গান আর মানুষের ভিড়ে।"),
    ("final", "work", "জনাব হোসেন,\nআমাদের মুদ্রণ সেবায় আগ্রহ প্রকাশের জন্য ধন্যবাদ। আপনার অনুরোধ অনুযায়ী ৫০০টি পুস্তিকার (এ৫, পূর্ণ রঙিন) দরপত্র সংযুক্ত করা হলো; প্রতিটির দাম ৳৪২। চূড়ান্ত নকশা অনুমোদনের পর ৫ কর্মদিবসের মধ্যে সরবরাহ করা হবে। কাজটি করতে চাইলে অনুগ্রহ করে ২০ মার্চের মধ্যে জানান।\nশুভেচ্ছান্তে,\nফারহা"),
]
