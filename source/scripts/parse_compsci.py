"""Computer Science for CSS (FPSC optional Group I) from the owner's two Word files (24 Dec 2026):
inputs/compsci/notes.docx and inputs/compsci/mcqs.docx (sections I.. in FPSC syllabus order; [CSS year] tags for past questions).
Writes source/data/compsci.json"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_polsci as P

P.INP = os.path.join(HERE, '..', 'inputs', 'compsci')
OUT = os.path.join(HERE, '..', 'data', 'compsci.json')
SUBJECT = 'Computer Science for CSS'
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII']
TOPICS = ['The Paper; Introduction to Computing: History, Hardware, Software, Number Systems, Computer Security, Ethics and the Law', 'Programming Fundamentals in C and C++', 'The Object-Oriented Paradigm: Classes, Inheritance, Polymorphism, Templates, the STL, Files and Exceptions', 'Algorithms: Analysis, Recursion, Sorting, Searching, Design Paradigms, Graph Algorithms, Heuristic Search, Genetic Algorithms and Encryption (DES, RSA)', 'Data Structures: Arrays, Stacks, Queues, Linked Lists, Trees, Heaps, Hash Tables and Graphs', 'Software Engineering: Process Models, Agile, Requirements, Design and UML, Testing, Quality, Maintenance and Project Management', 'Compiler Construction: Lexical Analysis, Parsing, Semantic Analysis, Intermediate Code, Code Generation and Optimization', 'Computer Organization and Architecture: Performance, Instruction Sets, RISC and CISC, Pipelining, Memory Hierarchy, I/O and Parallelism', 'Computer Communications and Networks: Layers, Physical and Data Link, IP and Routing, TCP and UDP, Application Protocols and Security', 'Operating Systems: Processes, Threads, Scheduling, Synchronization, Deadlocks, Memory Management, Virtual Memory, File Systems and Protection', 'Database Systems: Models, ER Design, Relational Algebra, SQL, Normalization, Transactions, Concurrency, Recovery and Indexing', 'Digital Image Processing: Fundamentals, Enhancement, Frequency Domain, Restoration, Colour, Morphology, Segmentation, Features and Compression', 'Web Engineering and Technologies: Architecture, HTTP, HTML, CSS, JavaScript and the DOM, XML and JSON, PHP, Web Security, SEO and Modern Practice']

def topic_of(h1):
    m = re.match(r'([IVX]+)\.\s', h1.strip())
    return ROMAN.index(m.group(1)) if m and m.group(1) in ROMAN else None

P.TOPICS = [(n, n, '') for n in TOPICS]
P.topic_of = topic_of
P.GUIDE = ('About These MCQs',)
# Checked 24 Dec 2026: see the comment below each fix.
# Every key checked 24 Dec 2026 and every numerical recomputed (two's complement, hex, RSA phi, postfix, Amdahl, M/M/1, subnetting,
# LRU, FCFS waiting time, paging, TLB, image size and transmission time, cyclomatic complexity, PERT): all right. Three past
# questions made exact so that one option alone is right.
QFIX = {
    'A function must change the value of the variable passed to it. The parameter should be passed:': {
        'q': 'In C++, a function must change the variable passed to it without using pointer syntax. The parameter should be passed:',
        'why': 'A reference parameter is an alias for the caller’s variable, so assignments inside the function change it; no * or & is needed at the call. A pointer would also work, but it needs pointer syntax.', 'other': ''},
    'Which language cannot express all four common forms of inheritance through classes?': {
        'o': ['Python', 'Java', 'C++', 'None of these'], 'a': 1, 'other': '',
        'why': 'Java allows only single inheritance of classes, so multiple (and hence hybrid) inheritance must come through interfaces. C++ and Python both allow a class to inherit from several classes. (The 2024 paper offered Kotlin, which has the same restriction as Java, so it is replaced here.)'},
    'Which normal form is based on functional dependency?': {
        'q': 'Which normal form removes transitive dependencies of non-key attributes on the key?',
        'why': '3NF requires that no non-key attribute depend transitively on the key (through another non-key attribute). 2NF removes partial dependencies on part of a composite key, 1NF requires atomic values and 4NF removes multivalued dependencies. (The 2025 paper asked which form is based on functional dependency, which fits 2NF as well.)', 'other': ''},
}
NOTE_FIX = {}
PREP_FIX = [
]
EX_ADD = {}
DROP = set()
P.QFIX = QFIX
P.NOTE_FIX = NOTE_FIX
# Notes as written end each section with "Not checked against a source:" (the author's list of points given in paraphrase or summary);
# on the site it reads as advice to the student. A named answer site in the notes is replaced by plain words (owner's rule).
def _prep(h):
    h = h.replace('<p><strong>Not checked against a source:</strong></p>', '<p><strong>Check these points in the bare text or the report before you quote them:</strong></p>')
    for a, b in PREP_FIX:
        n = len(re.findall(a, h))
        if not n: print('WARNING: PREP_FIX matched nothing:', a[:60])
        h = re.sub(a, b, h)
    if 'cssprep' in h: print('WARNING: a named answer site is left in the notes')
    return h
P.PREP_HTML = _prep

# questions about the CSS paper itself: never borrowed by other exams
LOCAL = re.compile(r'\b(CSS|FPSC|syllabus|the paper|examiner)\b', re.I)

def main():
    qs = P.mcqs()
    guide, nt = P.notes()
    alln = ''.join(nt.values())
    for k, v in NOTE_FIX.items():
        if v not in alln: print('WARNING: NOTE_FIX not applied:', k[:70])
    for k in list(QFIX) + list(DROP) + list(EX_ADD):
        if not any(q['q'] == k for v in qs.values() for q in v): print('WARNING: QFIX matches nothing:', k[:70])
    topics = []
    for i, name in enumerate(TOPICS):
        items = []
        for q in qs.get(i, []):
            if q['q'] in DROP: continue
            q.update(QFIX.get(q['q'], {}))
            ex, seen = [], set()
            for sent in re.split(r'(?<=[.!?])\s+', q['why'] + ' ' + q['other']):
                k = sent.strip().lower()
                if k and k not in seen: seen.add(k); ex.append(sent.strip())
            it = {'q': q['q'], 'o': q['o'], 'a': q['a'], 'ex': ' '.join(ex) + EX_ADD.get(q['q'], '')}
            if q['src']: it['src'] = P.src_label(q['src'])
            if LOCAL.search(q['q']): it['local'] = True
            items.append(it)
        topics.append({'num': ROMAN[i], 'name': name, 'notes': nt.get(i, ''), 'qs': items})
    json.dump({'subject': SUBJECT, 'guide': guide, 'topics': topics}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(SUBJECT + ':', sum(len(t['qs']) for t in topics), 'questions;', ', '.join(f"{t['num']} {len(t['qs'])}/{len(t['notes'])//1000}k" for t in topics),
          '; local', sum(1 for t in topics for q in t['qs'] if q.get('local')))

if __name__ == '__main__':
    main()
