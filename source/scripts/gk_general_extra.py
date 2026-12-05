"""Justujuu-written MCQs (Dec 2026) added to the owner's Sports and Nobel Prize banks by parse_gk2026.py:
the 2025 and 2026 Nobel laureates (checked on nobelprize.org) and the big international sports events of 2026
(ICC Men's T20 World Cup, FIFA World Cup; checked on icc-cricket.com, fifa.com and news reports).
Pakistan's own 2026 sports results are in the "Pakistan Current Affairs 2026: Sports" topic, not here.
Q(question, right answer, wrong1, wrong2, wrong3)."""
import hashlib, random

def Q(q, right, *wrong):
    o = [right, *wrong]; random.Random(hashlib.md5(q.encode()).hexdigest()).shuffle(o)
    return {'q': q, 'o': o, 'a': o.index(right)}

NOBEL = 'Nobel Prizes'
CRICKET = 'Sports: Cricket'
FOOTBALL = 'Sports: Hockey, Football and Squash'

EXTRA = {
NOBEL: [
 # 2026
 Q('Who received the Nobel Peace Prize 2026?', 'Navi Pillay', 'María Corina Machado', 'Narges Mohammadi', 'Antonio Guterres'),
 Q('Navi Pillay, the 2026 Nobel Peace laureate, is a jurist from:', 'South Africa', 'Kenya', 'India', 'Nigeria'),
 Q('The Nobel Peace Prize 2026 was awarded to Navi Pillay for her efforts to promote:', 'Peace and international law', 'Girls’ education', 'Nuclear disarmament', 'Press freedom'),
 Q('Navi Pillay earlier headed which UN office?', 'UN High Commissioner for Human Rights', 'UN High Commissioner for Refugees', 'UN Development Programme', 'UN Environment Programme'),
 Q('Who received the Nobel Prize in Literature 2026?', 'Anne Carson', 'László Krasznahorkai', 'Han Kang', 'Margaret Atwood'),
 Q('Anne Carson, the 2026 Literature laureate, is a poet and translator from:', 'Canada', 'United States', 'Ireland', 'Australia'),
 Q('Who alone received the Nobel Prize in Physics 2026?', 'Francis Halzen', 'John Clarke', 'Geoffrey Hinton', 'Roger Penrose'),
 Q('The Nobel Prize in Physics 2026 honoured work on the IceCube observatory and the discovery of high-energy:', 'Neutrinos from space', 'Gravitational waves', 'Gamma-ray bursts', 'Dark matter particles'),
 Q('The IceCube Neutrino Observatory, linked to the 2026 Physics prize, is located at the:', 'South Pole', 'North Pole', 'Atacama Desert', 'Mauna Kea, Hawaii'),
 Q('Who shared the Nobel Prize in Chemistry 2026?', 'Henri B. Kagan and Kenso Soai', 'Susumu Kitagawa and Omar Yaghi', 'David Baker and John Jumper', 'Moungi Bawendi and Louis Brus'),
 Q('The Nobel Prize in Chemistry 2026 was for discoveries in asymmetric organic synthesis, which concerns molecules that are:', 'Mirror images of each other', 'Radioactive isotopes', 'Long polymer chains', 'Metal–organic frameworks'),
 Q('The Nobel Prize in Physiology or Medicine 2026 was awarded for discoveries concerning:', 'Light-gated ion channels and optogenetics', 'Regulatory T cells', 'MicroRNA', 'mRNA vaccines'),
 Q('Which trio received the Nobel Prize in Physiology or Medicine 2026?', 'Karl Deisseroth, Peter Hegemann and Georg Nagel', 'Mary Brunkow, Fred Ramsdell and Shimon Sakaguchi', 'Victor Ambros and Gary Ruvkun', 'Katalin Karikó and Drew Weissman'),
 Q('Who shared the Economics prize 2026 for microeconomic foundations of macroeconomic stabilisation?', 'Robert E. Hall and Michael Woodford', 'Joel Mokyr and Philippe Aghion', 'Ben Bernanke and Douglas Diamond', 'Abhijit Banerjee and Esther Duflo'),
 # 2025
 Q('Who received the Nobel Peace Prize 2025?', 'María Corina Machado', 'Navi Pillay', 'Nihon Hidankyo', 'Narges Mohammadi'),
 Q('María Corina Machado, the 2025 Nobel Peace laureate, is an opposition leader from:', 'Venezuela', 'Colombia', 'Cuba', 'Bolivia'),
 Q('Who received the Nobel Prize in Literature 2025?', 'László Krasznahorkai', 'Anne Carson', 'Han Kang', 'Jon Fosse'),
 Q('László Krasznahorkai, the 2025 Literature laureate, is a writer from:', 'Hungary', 'Poland', 'Romania', 'Czech Republic'),
 Q('The Nobel Prize in Physics 2025 (John Clarke, Michel Devoret and John Martinis) was for showing quantum tunnelling in:', 'An electric circuit', 'A neutron star', 'A living cell', 'A laser beam'),
 Q('The Nobel Prize in Chemistry 2025 (Kitagawa, Robson and Yaghi) was for developing:', 'Metal–organic frameworks', 'Quantum dots', 'CRISPR gene editing', 'Lithium-ion batteries'),
 Q('The Nobel Prize in Physiology or Medicine 2025 (Brunkow, Ramsdell and Sakaguchi) was for discoveries about:', 'Peripheral immune tolerance', 'Optogenetics', 'MicroRNA', 'The hepatitis C virus'),
 Q('Who shared the Economics prize 2025 for explaining innovation-driven economic growth?', 'Joel Mokyr, Philippe Aghion and Peter Howitt', 'Robert E. Hall and Michael Woodford', 'Daron Acemoglu, Simon Johnson and James A. Robinson', 'Claudia Goldin and Esther Duflo'),
],
CRICKET: [
 Q('Which team won the ICC Men’s T20 World Cup 2026?', 'India', 'New Zealand', 'England', 'South Africa'),
 Q('Whom did India beat in the final of the ICC Men’s T20 World Cup 2026?', 'New Zealand', 'England', 'South Africa', 'Australia'),
 Q('Where was the final of the ICC Men’s T20 World Cup 2026 played?', 'Ahmedabad', 'Colombo', 'Mumbai', 'Kolkata'),
 Q('Which two countries co-hosted the ICC Men’s T20 World Cup 2026?', 'India and Sri Lanka', 'India and Bangladesh', 'Australia and New Zealand', 'West Indies and USA'),
 Q('By what margin did India win the T20 World Cup 2026 final?', '96 runs', '7 runs', '5 wickets', '9 wickets'),
 Q('With the 2026 title, India became the first team to win the Men’s T20 World Cup:', 'Three times', 'Twice', 'Four times', 'Away from home'),
 Q('Who captained India to the T20 World Cup 2026 title?', 'Suryakumar Yadav', 'Rohit Sharma', 'Shubman Gill', 'Hardik Pandya'),
 Q('Who was named Player of the Tournament at the ICC Men’s T20 World Cup 2026?', 'Sanju Samson', 'Jasprit Bumrah', 'Abhishek Sharma', 'Mitchell Santner'),
 Q('Which countries will host the next ICC Men’s T20 World Cup in 2028?', 'Australia and New Zealand', 'England and Ireland', 'Pakistan and UAE', 'South Africa and Zimbabwe'),
],
FOOTBALL: [
 Q('Which country won the FIFA World Cup 2026?', 'Spain', 'Argentina', 'France', 'Brazil'),
 Q('Whom did Spain beat in the FIFA World Cup 2026 final?', 'Argentina', 'France', 'Portugal', 'Germany'),
 Q('Who scored the only goal of the FIFA World Cup 2026 final, in extra time?', 'Ferran Torres', 'Lamine Yamal', 'Mikel Merino', 'Lionel Messi'),
 Q('Where was the FIFA World Cup 2026 final played?', 'New York New Jersey Stadium, East Rutherford', 'Estadio Azteca, Mexico City', 'BMO Field, Toronto', 'Rose Bowl, Pasadena'),
 Q('Which three countries jointly hosted the FIFA World Cup 2026?', 'United States, Canada and Mexico', 'United States, Mexico and Costa Rica', 'Canada, Mexico and Cuba', 'United States, Canada and Brazil'),
 Q('The FIFA World Cup 2026 was the first with how many teams?', '48', '32', '40', '64'),
 Q('The 2026 title was Spain’s FIFA World Cup win number:', 'Two', 'One', 'Three', 'Four'),
 Q('Which three countries will be the main hosts of the FIFA World Cup 2030?', 'Morocco, Portugal and Spain', 'Brazil, Colombia and Chile', 'Saudi Arabia, Egypt and Greece', 'England, Scotland and Ireland'),
 Q('Which country will host the FIFA World Cup 2034?', 'Saudi Arabia', 'Qatar', 'Australia', 'China'),
],
}
