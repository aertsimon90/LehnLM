from difflib import SequenceMatcher

class LehnLM:
	def __init__(self):
		self.texts = []
		self.lentexts = 0
		self.words = []
	def add(self, text):
		self.texts.append(text)
		self.lentexts += len(text)
		for h in text.split():
			if h not in self.words:
				self.words.append(h)
	def remove(self, text):
		if text in self.texts:
			self.texts.remove(text)
			words = []
			lentexts = 0
			for h in self.texts:
				lentexts += len(h)
				for h2 in h.split():
					if h2 not in words:
						words.append(h2)
			self.words = words
			self.lentexts = lentexts
	def remove_has(self, text):
		for h in list(self.texts):
			if text in h:
				self.texts.remove(h)
		words = []
		lentexts = 0
		for h in self.texts:
			lentexts += len(h)
			for h2 in h.split():
				if h2 not in words:
					words.append(h2)
		self.words = words
		self.lentexts = lentexts
	def replace_inner(self, text, text2):
		for h in list(self.texts):
			if text in h:
				self.texts.remove(h)
				h = h.replace(text, text2)
				self.texts.append(h)
		words = []
		lentexts = 0
		for h in self.texts:
			lentexts += len(h)
			for h2 in h.split():
				if h2 not in words:
					words.append(h2)
		self.words = words
		self.lentexts = lentexts
	def process(self, p, maxlength=32, responses=1, requiremaxlength=True, spaces=None, optimization_spaces=True):
		response_mosts = {}
		lenp = len(p)
		if spaces == None:
			spaces = max(int((lenp+maxlength)/2), 1)
		if optimization_spaces:
			spaces += min(int(self.lentexts/1024), spaces)
		for text in self.texts:
			mosts = {}
			ns = []
			lentext = len(text)
			spacerange = []
			for n in range(lentext):
				if n%spaces == 0 or n == 0:
					spacerange.append(n)
			for n in spacerange:
				n = max(n-lenp, 0)
				if n not in ns:
					ns.append(n)
					t = text[n:n+lenp]
					s = SequenceMatcher(None, t, p).ratio()
					st = text[n+lenp:n+lenp+maxlength]
					while s in mosts:
						s += 0.000000000000001
						
					mosts[s] = st
			if len(mosts) > 0:
				for v, h in mosts.items():
					if requiremaxlength:
						v += (len(h)/maxlength)/2
					while v in response_mosts:
						v += 0.000000000000001
					response_mosts[v] = h
		response_mosts = dict(sorted(response_mosts.items(), key=lambda item: item[0], reverse=True))
		return [h for v, h in response_mosts.items()][:responses]
	def restore(self, text, replacewords=True, minseq=0.3):
		new = []
		for h in text.split():
			if h not in self.words:
				if replacewords:
					most = ""
					mostv = 0
					for h2 in self.words:
						v = SequenceMatcher(None, h, h2).ratio()
						if v >= mostv and v >= minseq:
							mostv = v
							most = h2
					if most != "":
						new.append(most)
			else:
				new.append(h)
		return " ".join(new)
