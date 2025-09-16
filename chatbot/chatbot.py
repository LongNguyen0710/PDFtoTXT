def bot_shout(payload):
    shout_massage = ' '.join(word.upper() for word in payload)
    bot_say(payload)

bot_shout(['i','love','python'])
bot_shout(['channel','2','is','ABC'])
