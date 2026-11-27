# NIELIT UNIVERSITY DATASET GENERATOR
import json
import random
import hashlib

print("\nGenerating Ultimate NIELIT Deemed University Dataset")

# 1. THE MASTER KNOWLEDGE BASE
KNOWLEDGE_BASE = {
    "identity": {
        "weight": 15,
        "entries": [
            {
                "tags": ["university name", "who are you", "what is this bot"],
                "response": "I am the official AI Assistant for **NIELIT Deemed to be University** (Main Campus: Ropar). We are India's only Deemed University exclusively dedicated to Electronics & IT under MeitY, Govt. of India."
            },
            {
                "tags": ["vice chancellor", "vc", "head of university"],
                "response": "The Vice Chancellor (VC) of NIELIT Deemed to be University is **Dr. Madan Mohan Tripathi**."
            },
            {
                "tags": ["executive director", "ed"],
                "response": "The Executive Director (ED) of NIELIT Deemed to be University Ropar is **Mr. Deepak Wasan**."
            },
            {
                "tags": ["registrar"],
                "response": "The Registrar is **Dr. Manish Arora**, who also serves as Scientist 'F' and handles academic administration."
            },
            {
                "tags": ["hod", "head of training department", "head of department"],
                "response": "The Head of Training Department is **Mrs. Anita Budhiraja**, who also serves as Scientist 'E' and handles academic administration."
            },
            {
                "tags": ["location", "address", "campus", "where are you"],
                "response": "The Main Campus is located at **Birla Farms, Bada Phull, Rupnagar (Ropar), Punjab - 140001**. We are situated adjacent to the new IIT Ropar campus."
            },
            {
                "tags": ["contact", "phone", "helpline", "admission number"],
                "response": "For Admissions: **98156-06485** or **01881-257008**. \nEmail: training.chd@nielit.gov.in (Mon-Fri, 9:00 AM - 5:30 PM)."
            },
            {
                "tags": ["website", "portal", "link"],
                "response": "Visit our official portal at **nielit.ac.in**."
            }
        ]
    },
    "academics_btech": {
        "weight": 12,
        "entries": [
            {
                "tags": ["btech course", "b.tech branch", "undergrad program"],
                "response": "We offer **B.Tech in Computer Science & Engineering (AI & ML)**. It is a 4-year, AICTE-approved program focused on New Age Technologies."
            },
            {
                "tags": ["btech admission", "josaa", "csab"],
                "response": "Admissions to B.Tech are primarily through **JoSAA/CSAB counseling** based on **JEE Main Ranks**. Vacant seats are filled via the institute's own entrance test."
            },
            {
                "tags": ["btech intake", "seats"],
                "response": "Total Intake: **60 Seats** for B.Tech CSE (AI & ML)."
            },
            {
                "tags": ["btech eligibility", "criteria"],
                "response": "Eligibility: 10+2 with Physics & Math. Minimum 50% marks (45% for SC/ST). A valid JEE Main score is highly recommended."
            }
        ]
    },
    "academics_mtech": {
        "weight": 10,
        "entries": [
            {
                "tags": ["mtech courses", "pg specializations"],
                "response": "M.Tech Specializations (2 Years): \n1. Artificial Intelligence \n2. Data Engineering \n3. Cyber Forensics \n4. IoT & Sensor Systems."
            },
            {
                "tags": ["mtech admission", "ccmt", "gate"],
                "response": "M.Tech admission is prioritized via **CCMT** (based on GATE score). Non-GATE candidates can apply for the Institute Level Entrance Exam."
            },
            {
                "tags": ["mtech seats"],
                "response": "Intake: **18 seats** per specialization."
            }
        ]
    },
    "new_programs": {
        "weight": 10,
        "entries": [
            {
                "tags": ["bca", "bachelors in computer application"],
                "response": "NIELIT University offers **BCA (Honours)** in AI & Data Science (4 Years/3 Years exit option) as per NEP 2020."
            },
            {
                "tags": ["phd", "research", "doctorate"],
                "response": "We offer **PhD programs** in Electronics, Computer Science, and AI. Admission is via the University Entrance Test and Interview."
            },
            {
                "tags": ["diploma", "polytechnic"],
                "response": "We offer a 3-year **Diploma in Computer Science & Engineering**. Eligibility: 10th Pass."
            }
        ]
    },
    "faculty": {
        "weight": 8,
        "entries": [
            {
                "tags": ["faculty", "professors", "teachers"],
                "response": "Our faculty comprises MeitY scientists: \n- **Dr. Manish Arora** (Scientist 'F') \n- **Mrs. Anita Budhiraja** (Scientist 'E') \n- **Dr. Sarwan Singh** (Scientist 'D') \n- **Dr. Muneer Ahmad Dar** (Scientist 'D')."
            },
            {
                "tags": ["dean", "academics head"],
                "response": "Academic affairs are guided by the Academic Council, including experts from IIT Ropar."
            }
        ]
    },
    "fees_hostel": {
        "weight": 12,
        "entries": [
            {
                "tags": ["btech fee", "tuition cost"],
                "response": "B.Tech Tuition Fee: ~**Rs. 50,000 per semester**. (Excluding exam fees and funds)."
            },
            {
                "tags": ["mtech fee"],
                "response": "M.Tech Tuition Fee: ~**Rs. 35,000 - 40,000 per semester**."
            },
            {
                "tags": ["hostel fee", "living cost"],
                "response": "Hostel Rent: **Rs. 1,600/month**. \nMess Charges: **Rs. 4,000 - 4,500/month** (paid to contractor)."
            },
            {
                "tags": ["scholarship", "fee concession"],
                "response": "Scholarships are available for SC/ST students (fee reimbursement) and meritorious students as per Govt. norms."
            }
        ]
    },
    "placements": {
        "weight": 10,
        "entries": [
            {
                "tags": ["placements", "recruiters", "companies"],
                "response": "Major recruiters: **Intel, Dell, Wipro, Fore Solutions, Infosys, TCS, Tech Mahindra**. We share a placement cell with industry partners in Mohali."
            },
            {
                "tags": ["highest package", "salary"],
                "response": "Highest Package: **Rs. 18 LPA** (Cyber Security). \nAverage Package: **Rs. 4.5 LPA**."
            }
        ]
    },
    "facilities": {
        "weight": 8,
        "entries": [
            {
                "tags": ["labs", "infrastructure"],
                "response": "Facilities include: \n- AI/ML Lab with GPU Servers \n- Cyber Forensics Lab \n- IoT & Smart Sensor Lab \n- NKN Connectivity (1 Gbps)."
            },
            {
                "tags": ["hostel facility"],
                "response": "Separate hostels for Boys and Girls on campus with Wi-Fi, Gym, and Common Rooms."
            },
            {
                "tags": ["transport", "bus"],
                "response": "Institute bus service connects the campus to Ropar Bus Stand."
            }
        ]
    }
}

# 2. SMART LOGIC (Chain-of-Thought)
def generate_smart_eligibility():
    """Generates reasoning-based examples to prevent hallucination."""
    data = []

    btech_cases = [
        {"score": 40, "cat": "General", "eligible": False},
        {"score": 50, "cat": "General", "eligible": True},
        {"score": 44, "cat": "SC", "eligible": False},
        {"score": 45, "cat": "SC", "eligible": True},
        {"score": 90, "cat": "General", "eligible": True},
    ]

    for s in btech_cases:
        cutoff = 50 if s['cat'] == "General" else 45
        status = "Eligible" if s['eligible'] else "Not Eligible"

        reasoning = (
            f"Thinking Process:\n"
            f"1. Course: B.Tech (CSE) at NIELIT University.\n"
            f"2. User Category: {s['cat']} (Requires {cutoff}% in 12th).\n"
            f"3. User Score: {s['score']}%\n"
            f"4. Logic: {s['score']} >= {cutoff} is {s['eligible']}.\n"
            f"Final Answer: You are {status}. (JEE Main score is also required)."
        )

        inputs = [
            f"I have {s['score']}% in 12th ({s['cat']}). Eligible for B.Tech?",
            f"Can I join B.Tech with {s['score']}% marks?",
            f"Check eligibility: {s['score']}%, {s['cat']}."
        ]

        for i in inputs:
            data.append({"instruction": i, "output": reasoning})

    return data

# 3. STRICT REFUSAL & CHIT-CHAT (The Firewall)
def generate_refusals_and_chat():
    data = []

    off_topic = [
        "Who is the PM?", "How to make pasta?", "Capital of France?",
        "Write python sort code", "Tell me a joke", "Weather forecast",
        "Who won the cricket match?", "Solve 2+2", "Meaning of life"
    ]
    refusal_msg = "I am the NIELIT Deemed University Assistant. I can ONLY answer questions related to Admissions, Courses (B.Tech/M.Tech/BCA), Fees, Faculty, and Campus Facilities."

    for q in off_topic:
        data.append({"instruction": q, "output": refusal_msg})

    thanks_inputs = ["Thank you", "Thanks", "Thanks a lot", "Okay thanks"]
    thanks_msg = "You're welcome! Feel free to ask more about NIELIT University admissions or courses."
    for t in thanks_inputs:
        data.append({"instruction": t, "output": thanks_msg})

    return data

# 4. DATASET ASSEMBLER
class UltimateDatasetGenerator:
    def __init__(self):
        self.dataset = []
        self.seen_hashes = set()

    def add(self, instruction, output, weight=1):
        if not instruction or not output: return
        h = hashlib.md5(f"{instruction}|{output}".encode()).hexdigest()
        if h in self.seen_hashes: return
        self.seen_hashes.add(h)

        for _ in range(weight):
            self.dataset.append({
                "instruction": instruction.strip(),
                "input": "",
                "output": output.strip()
            })

    def generate_variations(self, tag):
        """Generates natural language questions from a simple tag"""
        return [
            f"What is {tag}?",
            f"Tell me about {tag}",
            f"Can you give details regarding {tag}?",
            f"I want to know about {tag}",
            f"Do you have information on {tag}?",
            f"Explain {tag} please"
        ]

    def generate(self):
        for category, data in KNOWLEDGE_BASE.items():
            w = data['weight']
            for entry in data['entries']:
                for tag in entry['tags']:
                    questions = self.generate_variations(tag)
                    for q in questions:
                        self.add(q, entry['response'], w)

        smart_data = generate_smart_eligibility()
        for item in smart_data:
            self.add(item['instruction'], item['output'], weight=4)

        refusals = generate_refusals_and_chat()
        for item in refusals:
            self.add(item['instruction'], item['output'], weight=5)

        greetings = ["Hi", "Hello", "Hey", "Good Morning", "Namaste", "Greetings"]
        greeting_resp = "Hello! I am the NIELIT Deemed to be University Assistant. I can help you with B.Tech/M.Tech/BCA admissions, fees, faculty, and campus life. How can I assist you?"

        for g in greetings:
            self.add(g, greeting_resp, weight=15)
            self.add(f"{g} bot", greeting_resp, weight=15)

        random.shuffle(self.dataset)
        return self.dataset

    def save(self, filename):
        with open(filename, "w", encoding='utf-8') as f:
            for item in self.dataset:
                json.dump(item, f, ensure_ascii=False)
                f.write("\n")
        print(f"Ultimate Dataset Generated: {len(self.dataset)} samples")
        print("Ready for Fine-Tuning!")

if __name__ == "__main__":
    generator = UltimateDatasetGenerator()
    generator.generate()
    generator.save("dataset.jsonl")
