class Player:
    def __init__(self):
        self.target = None
        self.generation = 0
        self.playing = False
        self.phrase = None

    def listen(self, note, sounding):
        if sounding:
            self.target = note
        return self.target

    def prepare(self, phrase):
        self.generation += 1
        return self.generation, phrase

    def stop(self):
        self.generation += 1
        self.playing = False
        self.phrase = None

    def ready(self, request):
        generation, phrase = request
        if not self.playing or generation == self.generation:
            self.playing = True
            self.phrase = phrase
