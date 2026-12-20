"""The narration of "Is the Tea Hot?", third text (2026-12-19, late evening). (id, words as they stand in the document and the subtitles[, words for the voice where they differ]). Words in capitals are words on the machine's tablets."""
import re
LINES=[
# 1. The photo
('01a','This is a cup of tea. I took a photo of it, sent it to one of the big AI models, and asked: is the tea hot?'),
('01b','Yes, it said, it looks hot. Steam is rising from the cup.'),
('01c',"And it's right. So how did it do that?"),
# 2. What a language model does
('02a',"What answered me is called a large language model, or LLM. Each answer is one very long calculation, and a computer gets through it much too fast for anybody to follow. So here's a small one that's slow enough to watch. Except instead of being made of code, it is made of gears and pulleys and string. And yes, all those mechanisms in the simulation are actually working."),
('02b',"In fact, this mechanical model works in the same way as the big ones. You give it some words, it works out which word should come next, and it puts that one on the end. Then it does it again for the word after that, and that's why a chatbot's answer turns up a word at a time."),
# 3. Tokens
('03a','Before I start it up, there are three words you need: token, embedding and weight.'),
('03b',"A sentence has to be cut into pieces before a model can do anything with it, and each piece is called a token. It's usually a word, or part of a long one. GPT-3, the model that ChatGPT grew out of, has a list of about fifty thousand. This machine has twenty-four, and they're these brass tablets."),
('03c','So our question is five tokens. IS. THE. TEA. HOT. Question mark.','So our question is five tokens. Is... the... tea... hot... question mark.'),
('03d',"This machine only does words, so it'll have to answer without the photo."),
# 4. Embeddings
('04a','Next, embedding. The machine can only work with numbers, so every token has a list of numbers to stand for it, and that list is its embedding. Here, the numbers are cut into the edges of the tablet as steps. The higher the step, the bigger the number, and there are thirteen on every tablet.'),
('04b',"Look at this corner. On TEA and CAT it's nearly the same, because they're both things. On HOT, it's cut another way. So words of the same kind have similar numbers."),
# 5. Weights
('05a',"And the last one's weight. The machine passes numbers on by moving rods, so this rod's movement can be read as a number: the further it moves, the bigger the number it represents. The rod tips this lever like a seesaw, and there's a pulley on the lever. Right at the end, the pulley moves as far as the rod does. Halfway to the middle, it only moves half as far. In the middle it doesn't move at all, and on the other side it goes the opposite way. So where the pulley sits determines how much the number actually influences the result, and that's called a weight. It's nothing to do with how heavy it is."),
('05b',"One string goes round eight of these pulleys, so it adds up how far all eight of them move. And that's most of what a language model does. It multiplies numbers by weights, and adds up the results."),
('05c',"Count every pulley, every step on the tablets and a small setting at the end of each string, and you get seven hundred and thirty-two numbers that can be adjusted. GPT-3 has a hundred and seventy-five billion of them. When people say how many parameters a model has, that's what they've counted."),
# 6. The question goes in
('06a',"Now we can ask it about the tea. The tablets ride along this chain and drop into the ring. What's in the ring is all the information the model has about our question, and in a chatbot that's called the context window."),
('06b',"And it starts to answer. I'll let it run for a bit. GREAT. QUESTION. All its answers start like that, because I thought it would be fun to make the model sycophantic, like real AIs. Each new word goes into the ring with the others. THE. TEA. IS."),
('06c',"The next word's the one that actually answers the question, so let's take that one slowly. There are three stages: the machine looks back at the words in the ring, it gives every word it knows a score, and it picks one."),
# 7. First stage: it looks back
('07a','First, it looks back. After THE TEA IS there could be HOT, or LATE, or MINE. That depends on the question, so the machine has to find the words in the ring that matter here.'),
('07b','IS is the newest word, and three of its numbers say what to look for: what kind of word, and whereabouts in the ring. The ring turns, and every word gets compared with those three numbers. The closer the match, the brighter the lamp over it. THE is a poor match. TEA is better, and HOT is the best.'),
('07c',"Then four numbers from every word are added up on these four dials, and the better a word matches, the more its numbers count. That's called attention. It's how a model works out which words matter for the next one. Here, they're TEA and HOT."),
('07d',"Every word's numbers get to the dials through this little wheel. If I lift it off, the machine can't look back any more. Is the tea hot? THE EGG IS PERHAPS HUNGRY. Is the train late? THE EGG IS PERHAPS HUNGRY. It can still make a sentence, but it doesn't know what it was asked."),
# 8. Second stage: every word gets a score
('08a',"I'll put the wheel back. So the numbers on the dials come mostly from TEA and HOT, but the machine still has to work out what to say about them. For MOON and HOT, it should say NOT HOT. For CAT and HOT, it's PERHAPS HOT. Working that out is what the weights on this wall are for.",'I\'ll put the wheel back. So the numbers on the dials come mostly from "tea" and "hot", but the machine still has to work out what to say about them. For "moon" and "hot", it should say "not hot". For "cat" and "hot", it\'s "perhaps hot". Working that out is what the weights on this wall are for.'),
('08b',"The dials move these rods, and every string on the wall adds up eight pulleys. Some pull the string in, and some let it out. If it's pulled in far enough, it passes the movement on. If not, a catch holds it, and nothing is passed on. A string with a catch like that is called a neuron, and which ones pass something on depends on the words."),
('08d',"What the neurons pass on goes to a second wall of weights, with a string for every word the machine knows. Each string lifts a rod, and how high the rod goes is that word's score. CHEESE is low. NOT is higher, and with NOT, the answer would be that the tea is not hot. PERHAPS is higher still. But HOT is the highest."),
# 9. Third stage: it picks one
('08e',"So now it picks one. This bar comes down, it lands on the highest rod, and the next word is HOT. The machine does all that once more for the full stop, and there's the answer. It's the right one, because this is one of the questions it was trained on."),
('08f','The big model did the same with my photo. The photo was cut up into little squares, and every square got its own list of numbers, like a word does. They were in its context window with the question, so when it looked back, it could find the squares with the steam.'),
('09a',"The machine doesn't have to pick the highest one every time, and that's what this cup of tea is for. There's a thermometer in it, which controls how hard the rods shake. The hotter the tea, the harder they shake, so now and then PERHAPS is higher than HOT when the bar comes down. THE TEA IS PERHAPS HOT."),
('09b',"Chatbots have a setting for that, and it's called temperature as well. It's why you can ask the same thing twice and get two different answers."),
# 10. Training
('10a','So how did all these pulleys get to the right places? Nobody worked that out by hand. At the start, all the pulleys and all the steps on the tablets were set at random. When I asked the machine about the tea then, it said ROUND, over and over, till the ring was full.'),
('10b',"So it was trained, on fifty-six questions with their answers. Take the place where the answer says HOT. HOT's rod should be the highest there. For every pulley, you can work out which way to move it so that HOT's rod goes up a bit and the others go down. A computer did that for every word of every answer, and then it moved all the pulleys and all the steps a tiny bit. That's one round of training.",'So it was trained, on fifty-six questions with their answers. Take the place where the answer says "hot". Hot\'s rod should be the highest there. For every pulley, you can work out which way to move it so that hot\'s rod goes up a bit and the others go down. A computer did that for every word of every answer, and then it moved all the pulleys and all the steps a tiny bit. That\'s one round of training.'),
('10c','After fifteen rounds, it said GREAT QUESTION! THE GREAT QUESTION! THE GREAT QUESTION! After thirty, THE EGG IS NOT HUNGRY. After a hundred, THE TEA IS PERHAPS HOT. And after eight hundred, it got all fifty-six right.','After fifteen rounds, it said: "Great question. The great question. The great question." After thirty: "The egg is not hungry." After a hundred: "The tea is perhaps hot." And after eight hundred, it got all fifty-six right.'),
('10d',"Remember this corner, the one that's nearly the same on TEA and CAT? It started out random as well. MOON and TRAIN ended up with it too, and HOT, LATE and ASLEEP ended up with a different one. Nobody told it which words were things. Words that get used in the same way end up with similar numbers, and that happens in the big models too."),
('10e',"And there's no one place in the machine that says the tea is hot. I can push any pulley I like to the middle, where it does nothing, and the machine still says the tea is hot, or PERHAPS HOT at worst. What it knows is spread over lots of pulleys.",'And there\'s no one place in the machine that says the tea is hot. I can push any pulley I like to the middle, where it does nothing, and the machine still says the tea is hot, or "perhaps hot" at worst. What it knows is spread over lots of pulleys.'),
('10f',"The big models are trained like this as well, on a huge amount of text, most of it from the internet. When the training's finished, the numbers stay as they are. Talking to a chatbot doesn't change them."),
# 11. Why it makes things up
('11a',"So why do chatbots make things up? This is the big model again, and the same question, but this time I haven't sent the photo. Yes, it says, you can see steam rising from the tea. It can't see any tea. I asked it a hundred times like that, and sixty-nine times it told me about steam."),
('11b',"This machine does that as well. I'll leave TEA out of the question. Is the... hot?"),
('11c','GREAT QUESTION! THE TEA IS HOT.','Great question! The tea is hot.'),
('11d',"When the machine gets to THE, it has to put some word next, even if it can't know which one. It was trained on the tea being hot, so when HOT is in the question, TEA gets the highest score."),
('11e',"Making something up like that is called hallucinating. But the machine did exactly what it does when it's right. It looked back, worked out the scores and picked the highest one. No part of it checks whether the answer is true."),
('11h',"That's why it helps to send the photo, or to let a chatbot look things up. Then what it needs is there in its context window, and attention can find it."),
# 12. How big the big ones are
('12a',"Attention and the neurons that come after it are called a layer. This machine has one. GPT-3 has ninety-six, and each one works on the numbers that come out of the one before. They're far bigger, too. To build GPT-3 in brass, you'd need two hundred and forty million of these machines. With room to walk round them, they'd cover Wales."),
('12b',"Even the big ones only ever work out the next word. That's enough to tell from a photo that the tea's hot, and some of them have passed a law exam that way. Nobody can properly explain how they do it, because there's far too much going on inside a model that big to follow it one pulley at a time."),
# 13. Morning
('13a',"It's morning, and the tea's been standing here all night. Is the tea hot?"),
('13b','GREAT QUESTION! THE TEA IS HOT.','Great question! The tea is hot.'),
]
VOC="IS THE GREAT QUESTION NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
def say(t):
    """the text for the voice: G.P.T. and L.L.M. letter by letter, the machine's words in small letters and quotes"""
    t=t.replace('ChatGPT','Chat G.P.T.').replace('GPT-3','G.P.T. three').replace('LLM','L.L.M').replace('L.L.M.','L.L.M.')
    w='|'.join(VOC)
    def q(m):
        s=m.group(1).lower();e=m.group(2) or '';b=t[:m.start()].rstrip();up=len(s.split())>1 and m.group(0)[0].isupper() and not b.endswith('says') or not b or b[-1] in '.!?:'
        return '"'+(s[0].upper()+s[1:] if up else s)+('.' if len(s.split())>1 and e=='.' else '')+'"'+(e if not(len(s.split())>1 and e=='.') else '')
    return re.sub(rf'\b((?:{w})\b(?: (?:{w})\b)*)([.!?])?',q,t)
LINES=[(l[0],l[1],l[2] if len(l)>2 else say(l[1])) for l in LINES]
if __name__=='__main__':
    n=sum(len(l[1].split()) for l in LINES);print(len(LINES),'lines',n,'words',sum(len(l[2]) for l in LINES),'letters to speak')
    import collections,sys;c=collections.Counter();N=collections.Counter()
    for l in LINES:c[l[0][:2]]+=len(l[1].split());N[l[0][:2]]+=1
    t=3.6
    for k,v in c.items():print(k,v,'words; begins about',f'{int(t//60)}:{int(t%60):02d}');t+=v/184*60+N[k]*.9+(3 if k in('02',) else 0)
    print('ends about',f'{int(t//60)}:{int(t%60):02d}')
    if len(sys.argv)>1:
        for l in LINES:
            if l[1]!=l[2]:print(l[0],l[2])
