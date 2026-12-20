"""The narration of "Is the Tea Hot?", line by line: id, text as printed in the subtitles, text for the voice where it differs.
The words of the machine are in capitals. For the voice they stand in quotes, one after another with a dot where they fall into the ring one by one."""
import re
LINES=[
# 1. the photo
("01a","This is a cup of tea. I took a photo of it, sent it to one of the big AI models, and asked: is the tea hot?"),
("01b","Yes, it said, it looks hot. Steam is rising from the cup."),
("01c","And it's right. So how did it do that?"),
# 2. what an LLM is
("02a","What answered me is called a large language model, or LLM. It's one very long calculation, and a computer gets through it much too fast for anybody to follow. So here's a small one that's slow enough to watch. It's made of gears and pulleys and string."),
("02b","It works in the same way as the big ones. You give it some words, it works out which word should come next, and it puts that one on the end. Then it does it again for the word after that, and that's why a chatbot's answer turns up a word at a time."),
# 3. tokens
("03a",'Before I start it up, there are three words you need: token, embedding and weight.'),
("03b","A sentence has to be cut into pieces before a model can do anything with it, and each piece is called a token. It's usually a word, or part of a long one. GPT-3, the model that ChatGPT grew out of, has a list of about fifty thousand. This machine has twenty-four, and they're these brass tablets."),
("03c","So our question is five tokens. IS. THE. TEA. HOT. Question mark.","So our question is five tokens. Is... the... tea... hot... question mark."),
("03d","This machine only does words, so it'll have to answer without the photo."),
# 4. embeddings
("04a","Next, embedding. The machine can only work with numbers, so every token has a list of numbers to stand for it, and that list is its embedding. Here, the numbers are cut into the edges of the tablet as steps. The higher the step, the bigger the number, and there are thirteen on every tablet."),
("04b","Look at this corner. On TEA and CAT it's nearly the same, because they're both things. On HOT, it's cut another way."),
# 5. weights
("05a","And the last one's weight. This rod brings in a number: the further it moves, the bigger the number. It tips this lever like a seesaw, and there's a pulley on the lever. Right at the end, the pulley moves as far as the rod does. Halfway to the middle, it only moves half as far. In the middle it doesn't move at all, and on the other side it goes the opposite way. So where the pulley sits decides how much of the number gets through, and that's called a weight. It's nothing to do with how heavy it is."),
("05b","One string goes round eight of these pulleys, so its end moves by all eight added together. And that's most of what a language model does. It multiplies numbers by weights, and adds them up."),
("05c","Count all the pulleys, and all the steps on the tablets, and you get seven hundred and thirty-two numbers. For GPT-3, it's a hundred and seventy-five billion. When people say how many parameters a model has, that's what they've counted."),
# 6. the question goes in
("06a","Now we can ask it about the tea. The tablets ride along this chain and drop into the ring. What's in the ring is all it has to go on, and in a chatbot that's called the context window."),
("06b","And it starts to answer. I'll let it run for a bit. GREAT. QUESTION. All its answers start like that. Each new word goes into the ring with the others. THE. TEA. IS."),
("06c","The next word's the one that answers the question, so let's take that one slowly."),
# 7. attention
("07a",'The newest word is IS, and almost anything could come after that, so the machine looks back at the other words. These steps on IS work like the cuts on a key. The ring turns, and every word that goes past gets tried against them. The better it fits, the brighter the lamp over it.'),
("07b",'THE hardly fits at all. TEA fits better, and HOT fits best.'),
("07c","The better it fits, the further out this little wheel sits on its disc, and the more of that word's numbers get added up on these four dials. That's called attention. It's how a model works out which words matter for the next one."),
("07d","Every word has to come through that wheel, so if I lift it off, you can see what attention was doing. Is the tea hot? THE EGG IS PERHAPS HUNGRY. Is the train late? THE EGG IS PERHAPS HUNGRY. It's still got the newest word to go on, so it can make a sentence. But nothing gets through from the question."),
# 8. neurons and scores
("08a","Let's put it back. What the dials have added up goes out on four rods. Four more numbers come straight from the tablet IS, because the newest word counts as well. All eight go to a wall of weights: twelve strings, with eight pulleys on each."),
("08b","Every string ends in a catch. If its eight pulleys add up to less than zero, the catch holds it, and nothing gets through. This time four of them are held, so the other eight do the work. With another question, it's different ones. A string with a catch like that is called a neuron."),
("08c","What gets through goes on to a second wall. That works in the same way, but it has a string for every word the machine knows. So every word gets a score, and the score is how high its rod goes. CHEESE is low. PERHAPS is quite high. HOT is the highest, so when the bar comes down, that's the one it lands on."),
("08d","HOT goes into the ring. It goes round once more for the full stop, and there's the answer. It's right, too, because this is one of the questions it was trained on."),
("08e","The big one did the same with my photo. The photo was cut up into little squares, and every square got its own list of numbers, like a word does. They were all in its context window with the question, and that's how it could look back and find the steam."),
# 9. temperature
("09a","It doesn't have to pick the highest one every time, and that's what the tea's for. There's a thermometer in the cup, and all it does is shake these rods. The hotter the tea, the harder it shakes them, so when the bar comes down, it's now and then a lower one that's on top. THE TEA IS PERHAPS HOT."),
("09b","Chatbots have a setting for that, and it's called temperature as well. It's why you can ask the same thing twice and get two different answers."),
# 10. training
("10a","You might wonder who worked out where all these pulleys have to go. Nobody did. At the start they were just anywhere, at random, and so were the steps on the tablets. When I asked it about the tea then, it said ROUND, over and over, till the ring was full."),
("10b","So it was trained. It was given fifty-six questions with their answers, always with the next word covered up, and it had to guess. Say the right word was HOT. You start at its rod and go back along the strings, and at every pulley you can see which way it would have to move to lift that rod a bit higher. A computer did that for all the pulleys and all the steps, with every question, and then they were all moved a tiny bit. That's one round."),
("10c","After fifteen rounds, it said GREAT QUESTION! THE GREAT QUESTION! THE GREAT QUESTION! After thirty, THE EGG IS NOT HUNGRY. After a hundred, THE TEA IS PERHAPS HOT. And after eight hundred, it got all fifty-six right.",
       "After fifteen rounds, it said: \"Great question. The great question. The great question.\" After thirty: \"The egg is not hungry.\" After a hundred: \"The tea is perhaps hot.\" And after eight hundred, it got all fifty-six right."),
("10d","Remember this corner, the one that's nearly the same on TEA and CAT? It started out random as well. MOON and TRAIN ended up with it too, and HOT, LATE and ASLEEP ended up with a different one. Nobody told it which words were things. Words that get used in the same way end up with similar numbers, and that happens in the big models too."),
("10e","But you won't find a place in there where it says the tea's hot. If I push this pulley to the middle of its lever, where it does nothing, twenty-two of its answers change. If I do that to this one, none of them do. What it knows about tea is spread over a lot of them."),
("10f","The big models are trained like this as well, on a good part of the internet. When that's finished, the numbers stay as they are. Talking to a chatbot doesn't change them."),
# 11. making things up
("11a","So why do chatbots make things up? This is the big one again, and the same question, but this time I haven't sent the photo. Yes, it says, you can see steam rising from the tea. I asked it a hundred times like that, and sixty-nine times it told me about steam."),
("11b","This machine does that as well. I'll leave TEA out of the question. Is the... hot?"),
("11c","GREAT QUESTION! THE TEA IS HOT.","Great question. The tea is hot."),
("11d","It has to put something after THE. It was trained on the tea being hot, so when HOT is in the question, TEA gets the highest score, even though nobody mentioned any tea."),
("11e","That's called hallucinating. But it did exactly what it does when it's right. It compared the words, multiplied by the weights and picked the highest score. No part of it checks whether the answer's true."),
("11f",'It does it with things it was never taught, too. I took one of the fifty-six away, the one that says THE MOON IS ROUND, and trained it again from the start with all the others. Then I asked it: is the moon round?'),
("11g","GREAT QUESTION! THE MOON IS NOT ROUND.","Great question. The moon is not round."),
("11h","It sounds just as sure as when it's right. That's why it helps to send the photo, or to let a chatbot look things up. Then the answer's there in its context window, and attention can find it."),
# 12. scale
("12a","Attention and then neurons, that's called a layer. This machine has one. GPT-3 has ninety-six, and what comes out of one goes into the next. They're far bigger, too. To build all of it in brass, you'd need two hundred and forty million of these machines. With room to walk round them, they'd cover Wales."),
("12b","Even the big ones only ever work out the next word. That's enough to tell from a photo that the tea's hot, and some of them have passed a law exam that way. Nobody can properly explain how, because there's far too much going on in there to follow it like this."),
# 13. morning
("13a","It's morning, and the tea's been standing here all night. Is the tea hot?"),
("13b","GREAT QUESTION! THE TEA IS HOT.","Great question! The tea is hot."),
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
