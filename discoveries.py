# discoveries.py: the Discovery and Saved tables, plus every page that uses them.
# main.py calls register(app, db, User) once. Nothing else in main.py needs to change.
import random
from flask import render_template, request, redirect, session, abort


def register(app, db, User):

    # ---------- TABLES ----------
    class Discovery(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        title = db.Column(db.String(200), nullable=False)
        label = db.Column(db.String(40))              # short name shown on the rabbit hole map
        category = db.Column(db.String(40))
        minutes = db.Column(db.Integer, default=5)
        summary = db.Column(db.String(300))
        body = db.Column(db.Text)                     # paragraphs separated by a blank line
        art = db.Column(db.String(30), default='')    # colour class: art-blue, art-gold ...
        icon = db.Column(db.String(4), default='◉')
        related = db.Column(db.String(60), default='')  # ids of connected discoveries, e.g. "3,5,8"

    class Saved(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
        discovery_id = db.Column(db.Integer, db.ForeignKey('discovery.id'))

    # ---------- HELPERS ----------
    def my_saved():
        """Discoveries saved by the signed-in user, newest first."""
        uid = session.get('user_id')
        if not uid:
            return []
        rows = Saved.query.filter_by(user_id=uid).order_by(Saved.id.desc()).all()
        return [db.session.get(Discovery, r.discovery_id) for r in rows]

    def related_of(d):
        ids = [int(x) for x in (d.related or '').split(',') if x]
        return [db.session.get(Discovery, i) for i in ids if db.session.get(Discovery, i)]

    # ---------- PAGES ----------
    @app.route('/explore')
    def explore_db():
        current = request.args.get('c')
        q = Discovery.query
        if current:
            q = q.filter_by(category=current)
        cats = [c[0] for c in db.session.query(Discovery.category).distinct().order_by(Discovery.category)]
        return render_template('explore.html', items=q.all(), cats=cats, current=current)

    @app.route('/discovery/<int:id>')
    def discovery_db(id):
        d = db.session.get(Discovery, id)
        if not d:
            abort(404)
        is_saved = bool(session.get('user_id') and
                        Saved.query.filter_by(user_id=session['user_id'], discovery_id=id).first())
        return render_template('discovery.html', d=d, related=related_of(d), is_saved=is_saved)

    @app.route('/save/<int:id>', methods=['POST'])
    def save_db(id):
        if not session.get('user_id'):
            return redirect('/login')          # only saving needs an account
        row = Saved.query.filter_by(user_id=session['user_id'], discovery_id=id).first()
        if row:
            db.session.delete(row)             # already saved, so un-save
        else:
            db.session.add(Saved(user_id=session['user_id'], discovery_id=id))
        db.session.commit()
        return redirect(f'/discovery/{id}')

    @app.route('/rabbit-hole')
    def rabbit_hole_db():
        start = request.args.get('start', type=int)
        d = db.session.get(Discovery, start) if start else None
        if not d:
            d = random.choice(Discovery.query.all())
        return render_template('rabbit-hole.html', d=d, nodes=related_of(d))

    @app.route('/library')
    def library_db():
        if not session.get('user_id'):
            return render_template('library.html')          # the "sign in" version
        return render_template('my-library.html', items=my_saved())

    @app.route('/profile')
    def profile_db():
        if not session.get('user_id'):
            return redirect('/login')
        items = my_saved()
        counts = {}
        for d in items:
            counts[d.category] = counts.get(d.category, 0) + 1
        topics = sorted(counts.items(), key=lambda x: -x[1])
        return render_template('my-profile.html', items=items, topics=topics, total=len(items))

    # ---------- START-UP: create tables, add the first stories ----------
    with app.app_context():
        db.create_all()
        if Discovery.query.count() == 0:
            for s in STORIES:
                db.session.add(Discovery(**s))
            db.session.commit()


# ---------- THE STORIES (edit, add to, or remove these freely) ----------
STORIES = [
 dict(title="The Bloop: the ocean sound that baffled scientists", label="The Bloop", category="Science", minutes=6, art="art-blue", icon="◉", related="11,7,2",
  summary="An ultra-low sound recorded across the Pacific, and how scientists finally explained it.",
  body="""In 1997, underwater microphones in the Pacific Ocean, set up by the US government to listen for earthquakes and ship activity, recorded something unusual. It was an extremely low-frequency sound, loud enough to be picked up by sensors thousands of kilometres apart.

The sound rose and fell in a pattern that looked a little like a living creature's call, and that is what made people curious. Nobody knew of any animal that could make a noise that powerful, so the recording was nicknamed the Bloop.

Years later, researchers at the US National Oceanic and Atmospheric Administration compared it with recordings of icequakes, the sounds made when huge icebergs crack and break away in Antarctica. The match was strong, and the Bloop is now widely believed to have been ice.

The story is a good example of how science works: a strange signal, a lot of guessing, and finally a careful comparison that turned a mystery into an explanation."""),
 dict(title="Why octopuses have three hearts", label="Three hearts", category="Nature", minutes=4, art="art-purple", icon="◌", related="1,11,4",
  summary="Two hearts for the gills, one for the body, and blood that is not red.",
  body="""An octopus has three hearts. Two of them, called branchial hearts, send blood through the gills so it can pick up oxygen. The third, the systemic heart, then pumps that oxygen-rich blood around the rest of the body.

Octopus blood is also not red. It uses a copper-based molecule called hemocyanin to carry oxygen, which turns the blood blue. This works well in cold, low-oxygen water.

There is a catch. When an octopus swims, its systemic heart stops beating for a while, which is part of why octopuses often prefer to crawl along the sea floor instead. Swimming tires them out quickly."""),
 dict(title="The dancing plague of 1518", label="Dancing plague", category="History", minutes=5, art="art-gold", icon="⌘", related="9,8,4",
  summary="In Strasbourg, a woman started dancing in the street and would not stop.",
  body="""In July 1518, in the city of Strasbourg, a woman known as Frau Troffea began dancing in the street. She danced for days. Within a week, dozens of other people had joined her, and some accounts say the number grew to hundreds.

Local officials were not sure what to do. At first they decided the dancers needed to dance it out of their systems, so they opened guildhalls and even hired musicians. This probably made things worse.

Nobody knows for certain what caused it. Some people once blamed mould on bread, but most historians today doubt that. The most common explanation is mass psychogenic illness, where extreme stress, in this case during a period of famine and hardship, spreads through a group of people."""),
 dict(title="Why you can't tickle yourself", label="Tickling", category="Psychology", minutes=4, art="art-orange", icon="✳", related="8,3,5",
  summary="Your brain predicts your own touch, and a predicted touch does not tickle.",
  body="""When you move your own hand, part of your brain called the cerebellum predicts what the touch will feel like. Because it already knows what is coming, the sensation is turned down.

When someone else touches you, the brain cannot predict it, so the sensation arrives at full strength. That surprise is a big part of what makes tickling work.

Experiments in the late 1990s tested this using a robot arm. When the touch was delayed slightly or came from a different direction than the person expected, volunteers rated it as more ticklish. The less predictable the touch, the stronger the feeling."""),
 dict(title="How a pack of chewing gum started the barcode age", label="Barcodes", category="Technology", minutes=5, art="art-gold", icon="⌘", related="10,4,6",
  summary="The first product ever scanned at a checkout was a 10-pack of gum in Ohio.",
  body="""On 26 June 1974, a cashier at a supermarket in Troy, Ohio, scanned a pack of Wrigley's chewing gum. It is widely recognised as the first retail product sold using a barcode.

The idea went back to Norman Joseph Woodland and Bernard Silver, who patented an early version in the early 1950s. Woodland is said to have been inspired by Morse code, drawing lines in the sand with his fingers.

Barcodes only became practical once lasers and cheap computers made fast scanning possible. Today the same basic idea helps track billions of products every day."""),
 dict(title="The place where four countries almost meet", label="Four countries", category="Geography", minutes=4, art="art-blue", icon="✦", related="9,11,5",
  summary="At the Zambezi River, Botswana, Zambia, Zimbabwe and Namibia come remarkably close.",
  body="""Near the town of Kazungula in southern Africa, the borders of Botswana, Zambia, Zimbabwe and Namibia come together at the Zambezi River. It is one of the few places in the world where four countries come this close to meeting at a single point.

Whether they truly touch has been debated for decades. The gaps involved are tiny, and rivers shift their banks over time, which makes exact border lines hard to define.

The area has become busier in recent years. The Kazungula Bridge, which opened in 2021, now links Zambia and Botswana across the river and replaced a slow ferry crossing."""),
 dict(title="What happens if you fall into Jupiter?", label="Falling into Jupiter", category="Science", minutes=6, art="art-orange", icon="✳", related="1,11,6",
  summary="Jupiter has no surface to land on, only air that gets thicker and hotter.",
  body="""Jupiter is a gas giant, so there is no solid ground to land on. As you fell, the atmosphere would get thicker, hotter and under more and more pressure.

Deeper down, the pressure is so high that hydrogen stops behaving like a normal gas and becomes a dense fluid. Scientists think that even deeper, it may behave like a liquid metal.

In 1995, NASA's Galileo probe dropped into the atmosphere and kept sending data for roughly an hour before the pressure and heat ended its signal. It is the closest we have come to answering this question."""),
 dict(title="Your memory is not as reliable as you think", label="False memories", category="Psychology", minutes=5, art="art-purple", icon="◌", related="4,3,5",
  summary="One word in a question was enough to change what people remembered.",
  body="""In 1974, psychologists Elizabeth Loftus and John Palmer showed people films of car accidents and then asked how fast the cars were going. The wording changed one thing: some people were asked about the cars "smashing" into each other, others about them "hitting".

People who heard "smashed" guessed higher speeds. A week later, they were also more likely to say they had seen broken glass, even though there was none in the film.

The lesson is that memory is not a recording. Each time you remember something, your brain rebuilds it, and small details can be changed along the way."""),
 dict(title="The lost colony of Roanoke", label="Roanoke", category="History", minutes=6, art="", icon="⌂", related="3,6,8",
  summary="Over a hundred settlers vanished, leaving behind a single carved word.",
  body="""In 1587, about 115 English settlers set up a colony on Roanoke Island, in what is now North Carolina. Their governor, John White, sailed back to England for supplies.

War with Spain delayed his return for three years. When he finally got back in 1590, the settlement was empty. There were no signs of a battle, but the word CROATOAN had been carved into a post, probably the name of a nearby island or the people who lived there.

White never found his family, including his granddaughter Virginia Dare, the first English child born in the Americas. What happened to the settlers is still not known for certain."""),
 dict(title="Before social media, there were bulletin boards", label="Bulletin boards", category="Technology", minutes=5, art="art-gold", icon="⌘", related="5,9,4",
  summary="In 1978, two hobbyists in a Chicago snowstorm built an online message board.",
  body="""In 1978, during a big snowstorm in Chicago, two computer hobbyists, Ward Christensen and Randy Suess, built the first computerised bulletin board system, known as CBBS.

People used a modem to call it over the phone line. Only one person could be connected at a time, so everyone took turns leaving and reading messages.

By the 1980s, thousands of these small boards existed, many run by hobbyists from their own homes. Some, like The WELL in 1985, grew into communities that many people consider the ancestors of modern online forums and social media."""),
 dict(title="The deepest place on Earth", label="Mariana Trench", category="Geography", minutes=5, art="art-blue", icon="✦", related="1,7,2",
  summary="Almost 11 kilometres down, the pressure is more than a thousand times what we feel at the surface.",
  body="""The Mariana Trench in the western Pacific contains the deepest known point in the ocean, Challenger Deep, at almost 11 kilometres below the surface.

At that depth, the water pressure is more than a thousand times the pressure at sea level. In 1960, Jacques Piccard and Don Walsh reached the bottom in a vessel called the Trieste. In 2012, filmmaker James Cameron made the trip alone.

Even here, there is life. Small crustaceans and fish have been recorded in the deep trenches, showing how adaptable living things can be."""),
]
