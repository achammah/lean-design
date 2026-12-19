"""Names by atomic design (Brad Frost's five levels): atoms, molecules, organisms, templates, pages. One place for every name."""
# atom id: (name, group, what it is)
ATOMS = {
 'eyebrow': ('Eyebrow', 'Words', 'small label over a title'), 'title': ('Title', 'Words', 'the heading of a block or page'), 'scope': ('Scope', 'Words', 'period, place or part, beside a title'), 'subtitle': ('Subtitle', 'Words', 'second line under a title or name'),
 'name': ('Name', 'Words', 'the name of the one thing that a line, card or record is about'), 'body': ('Body text', 'Words', 'running text'), 'label': ('Label', 'Words', 'the word of a menu line, a tab, a fact, a field or a button-like sign'), 'value': ('Value', 'Words', 'the number or word that answers a label'), 'unit': ('Unit', 'Words', 'the unit of a value'),
 'delta': ('Delta', 'Words', 'how much up or down'), 'compare': ('Comparison', 'Words', 'what a value is compared with'), 'caption': ('Caption', 'Words', 'small note'), 'time': ('Time', 'Words', 'a date, an hour, an age'), 'count': ('Count', 'Words', 'how many'), 'total': ('Total', 'Words', 'the whole a value belongs to'), 'price': ('Price', 'Words', 'what it costs'), 'old-price': ('Old price', 'Words', 'the price before'),
 'crumb': ('Crumb', 'Words', 'a place above this one in a path'), 'hint': ('Hint', 'Words', 'example words inside an empty field'), 'help': ('Help text', 'Words', 'explains a field or a setting'), 'error': ('Error text', 'Words', 'what is wrong with a field'), 'key': ('Shortcut', 'Words', 'signs of the keyboard'), 'link': ('Link', 'Words', 'words that lead somewhere'), 'column-head': ('Column head', 'Words', 'the name of a table column'),
 'icon': ('Icon', 'Signs', ''), 'logo': ('Logo', 'Signs', ''), 'avatar': ('Avatar', 'Signs', 'the face or letters of one person or firm'), 'avatar-group': ('Avatar group', 'Signs', 'several faces that overlap'), 'flag': ('Flag', 'Signs', ''), 'dot': ('Dot', 'Signs', 'small coloured point for a state or a series'), 'tag': ('Tag', 'Signs', 'a word on a coloured or outlined ground'), 'tags': ('Tag set', 'Signs', 'several tags in a row'), 'badge': ('Badge', 'Signs', 'a count or mark in a small round shape'),
 'stars': ('Stars', 'Signs', ''), 'grip': ('Grip', 'Signs', 'handle to drag or resize'), 'chevron': ('Chevron', 'Signs', 'arrow that says: opens or goes on'), 'close': ('Close', 'Signs', ''), 'more': ('More', 'Signs', 'three dots'), 'divider': ('Divider', 'Signs', 'a thin line'),
 'image': ('Image', 'Pictures', ''), 'video': ('Video', 'Pictures', ''), 'map': ('Map picture', 'Pictures', ''), 'illustration': ('Illustration', 'Pictures', 'a drawing or a 3D thing'), 'qr': ('QR code', 'Pictures', ''),
 'plot-line': ('Line plot', 'Plots', ''), 'plot-area': ('Area plot', 'Plots', ''), 'plot-bars': ('Bar plot', 'Plots', 'standing bars'), 'plot-hbars': ('Lying bar plot', 'Plots', ''), 'plot-stack': ('Stacked bar plot', 'Plots', ''), 'plot-ring': ('Ring plot', 'Plots', 'donut or pie'), 'plot-spark': ('Sparkline', 'Plots', 'tiny plot with no axis'), 'plot-heat': ('Heat plot', 'Plots', ''), 'plot-units': ('Unit plot', 'Plots', 'one mark for each thing'), 'plot-dots': ('Dot plot', 'Plots', ''), 'plot-funnel': ('Funnel plot', 'Plots', ''), 'plot-time': ('Time bar plot', 'Plots', 'bars on a time line'), 'plot-flow': ('Flow plot', 'Plots', 'lines between points or boxes'), 'plot-radar': ('Radar plot', 'Plots', ''), 'plot-gauge': ('Gauge', 'Plots', ''), 'plot-candles': ('Candle plot', 'Plots', ''),
 'axis-x': ('Bottom axis', 'Plots', ''), 'axis-y': ('Left axis', 'Plots', ''), 'axis-right': ('Right axis', 'Plots', ''), 'legend': ('Legend', 'Plots', 'what each colour means'), 'callout': ('Callout', 'Plots', 'a value printed at its point'), 'progress-bar': ('Progress bar', 'Plots', ''), 'progress-ring': ('Progress ring', 'Plots', ''),
 'button-primary': ('Primary button', 'Controls', 'filled button'), 'button': ('Button', 'Controls', 'outlined, tinted or plain button with a word'), 'icon-button': ('Icon button', 'Controls', 'a button that is only a sign'), 'button-group': ('Button set', 'Controls', 'several equal buttons or icon buttons'), 'tab': ('Tab', 'Controls', 'one word of a tab line'), 'segment': ('Segmented control', 'Controls', 'two to five joined choices'), 'select': ('Select', 'Controls', 'shows the choice, opens a list'), 'search': ('Search box', 'Controls', ''), 'input': ('Input', 'Controls', 'box of one line'), 'textarea': ('Text area', 'Controls', 'box of several lines'), 'checkbox': ('Checkbox', 'Controls', ''), 'radio': ('Radio', 'Controls', ''), 'switch': ('Switch', 'Controls', ''), 'slider': ('Slider', 'Controls', ''), 'play': ('Play button', 'Controls', ''), 'pager': ('Pager', 'Controls', 'page numbers or dots'), 'day-cell': ('Day cell', 'Controls', 'one day of a calendar grid'),
 'spacer': ('Spacer', 'Space', 'free room that pushes apart'),
}
OLD = {'over': 'eyebrow', 'sub': 'subtitle', 'change': 'delta', 'versus': 'compare', 'note': 'caption', 'old': 'old-price', 'place': 'crumb', 'head': 'column-head', 'face': 'avatar', 'faces': 'avatar-group', 'chip': 'tag', 'chips': 'tags', 'check': 'checkbox', 'line': 'divider', 'pic': 'image', 'film': 'video', 'drawing': 'illustration', 'p-line': 'plot-line', 'p-area': 'plot-area', 'p-bars': 'plot-bars', 'p-hbars': 'plot-hbars', 'p-stack': 'plot-stack', 'p-ring': 'plot-ring', 'p-spark': 'plot-spark', 'p-heat': 'plot-heat', 'p-units': 'plot-units', 'p-dots': 'plot-dots', 'p-funnel': 'plot-funnel', 'p-time': 'plot-time', 'p-flow': 'plot-flow', 'axisx': 'axis-x', 'axisy': 'axis-y', 'axisr': 'axis-right', 'mark': 'callout', 'bar': 'progress-bar', 'ring': 'progress-ring', 'act': 'button-primary', 'act2': 'button', 'acts': 'button-group', 'tabs': 'tab', 'seg': 'segment', 'pick': 'select', 'find': 'search', 'field': 'input', 'area': 'textarea', 'pages': 'pager', 'gap': 'spacer'}
# component id: (name, level, group, what it is, old kind)
COMPONENTS = {
 'stat': ('Stat', 'molecule', 'Data', 'One number with its label and what it is compared with.', 'figure'),
 'list-item': ('List item', 'molecule', 'Data', 'One thing of a list, on one or two lines.', 'line'),
 'description-list': ('Description list', 'molecule', 'Data', 'Short facts: a label at one side, its value at the other.', 'facts'),
 'progress': ('Progress', 'molecule', 'Data', 'How far something is, against its limit.', 'meter'),
 'event': ('Event', 'molecule', 'Data', 'One thing with a time: in a calendar, on a time line, in a feed.', 'event'),
 'stepper': ('Stepper', 'molecule', 'Data', 'Where a person stands in an order.', 'steps'),
 'legend-block': ('Legend block', 'molecule', 'Data', 'A legend that stands outside its chart.', 'legend'),
 'card': ('Card', 'molecule', 'Things and people', 'One thing in a box: its image, its name, a few facts, its act.', 'card'),
 'user': ('User', 'molecule', 'Things and people', 'A small sign of a person: avatar, name, role.', None),
 'media': ('Media', 'molecule', 'Things and people', 'An image or video with what lies on it.', 'media'),
 'player': ('Player', 'molecule', 'Things and people', 'Start, stop, the time gone and the time left.', 'player'),
 'review': ('Review', 'molecule', 'Things and people', 'What a person says about a thing, with a score.', 'review'),
 'quote': ('Quote', 'molecule', 'Words', 'The words of one person, set apart.', 'quote'),
 'message': ('Message', 'molecule', 'Words', 'One turn of a talk, or one letter.', 'message'),
 'alert': ('Alert', 'molecule', 'Words', 'A banner, an alert, a toast.', 'notice'),
 'empty-state': ('Empty state', 'molecule', 'Words', 'What will stand here, and the one act that fills it.', 'empty'),
 'field': ('Field', 'molecule', 'Entering and choosing', 'One thing to enter or pick, with its label and its help.', 'field'),
 'choice': ('Choice', 'molecule', 'Entering and choosing', 'An option to pick, with what it means.', 'choice'),
 'search-field': ('Search field', 'molecule', 'Entering and choosing', 'One field that finds.', 'find'),
 'filter-bar': ('Filter bar', 'molecule', 'Entering and choosing', 'What narrows a set, and what is on.', 'filter'),
 'tabs': ('Tabs', 'molecule', 'Entering and choosing', 'Parts of one place, side by side.', 'tabs'),
 'button-row': ('Button row', 'molecule', 'Entering and choosing', 'A group of buttons, one of them first.', 'acts'),
 'upload': ('Upload', 'molecule', 'Entering and choosing', 'Where a file goes in, and how far it is.', 'upload'),
 'section-header': ('Section header', 'molecule', 'Frame', 'The title line of a block, outside of a box.', 'sectionhead'),
 'breadcrumb': ('Breadcrumb', 'molecule', 'Frame', 'The path to this place.', None),
 'logo-row': ('Logo row', 'molecule', 'Sites', 'Who uses it, as a row of logos.', 'logos'),
 'tooltip': ('Tooltip', 'molecule', 'Overlays', 'A few words or values at the pointer.', None),
 'top-bar': ('Top bar', 'organism', 'Frame', 'Where the person is, what they can search, who they are.', 'topbar'),
 'side-nav': ('Side navigation', 'organism', 'Frame', 'The places of the product, in groups.', 'sidemenu'),
 'bottom-nav': ('Bottom navigation', 'organism', 'Frame', 'Three to five places, within reach of the thumb.', 'footbar'),
 'toolbar': ('Toolbar', 'organism', 'Frame', 'The tools of the work, always at the same place.', 'toolbar'),
 'page-header': ('Page header', 'organism', 'Frame', 'The name of the place with its main act.', 'pagehead'),
 'site-footer': ('Site footer', 'organism', 'Sites', 'The last band of a site.', 'sitefoot'),
 'chart': ('Chart', 'organism', 'Data', 'One picture of the data, with its words.', 'chart'),
 'table': ('Table', 'organism', 'Data', 'Many records, one line each, the same facts in columns.', 'table'),
 'list': ('List', 'organism', 'Data', 'A titled block of list items that are not all alike, or with its own head and foot.', None),
 'map': ('Map', 'organism', 'Data', 'Things at their place.', 'map'),
 'calendar': ('Calendar', 'organism', 'Data', 'Days, weeks or hours as a grid.', 'calendar'),
 'diagram': ('Diagram', 'organism', 'Data', 'Boxes and lines: a process, a tree, a network.', None),
 'canvas': ('Canvas', 'organism', 'Data', 'A free area on which a person draws, places or edits.', None),
 'profile': ('Profile', 'organism', 'Things and people', 'A person or a firm as a whole: image, avatar, name, facts, acts.', 'person'),
 'record-header': ('Record header', 'organism', 'Things and people', 'The head of one record: a product, a company, a place.', 'thing'),
 'pricing-card': ('Pricing card', 'organism', 'Things and people', 'A plan or an offer: its name, its price, what it holds, its act.', 'price'),
 'post': ('Post', 'organism', 'Words', 'Who, when, the words, the image, the ways to answer.', 'post'),
 'text-block': ('Text block', 'molecule', 'Words', 'A title and running text.', 'text'),
 'code-block': ('Code block', 'molecule', 'Words', 'Lines of code or a terminal.', 'code'),
 'form': ('Form', 'organism', 'Entering and choosing', 'Several fields and the act that sends them.', 'form'),
 'composer': ('Composer', 'molecule', 'Entering and choosing', 'The field of a talk with its tools.', 'composer'),
 'hero': ('Hero', 'organism', 'Sites', 'The first band of a site.', 'hero'),
 'section': ('Section', 'organism', 'Sites', 'A later band of a long page, with one point.', 'band'),
 'dialog': ('Dialog', 'organism', 'Overlays', 'A window or sheet that is open on top.', 'layer'),
 'menu': ('Menu', 'organism', 'Overlays', 'A list of acts or choices that dropped from a control.', None),
 'popover': ('Popover', 'organism', 'Overlays', 'A small card that hangs from a control.', None),
 'gallery': ('Gallery', 'organism', 'Things and people', 'Several images of equal weight, as a grid or a strip.', None),
 'pagination': ('Pagination', 'molecule', 'Entering and choosing', 'Goes to the next part of a set: page numbers, dots, arrows.', None),
 'color-picker': ('Colour picker', 'molecule', 'Entering and choosing', 'Colours to choose from, or a field of colour.', None),
 'time-scrubber': ('Time scrubber', 'molecule', 'Entering and choosing', 'A line of time with a handle that moves what is shown.', None),
 'floating-button': ('Floating button', 'molecule', 'Frame', 'One act that stays over the page.', None),
 'status-bar': ('Status bar', 'molecule', 'Frame', 'A thin line at the edge with the state of the work.', None),
 'skeleton': ('Skeleton', 'molecule', 'Words', 'Grey shapes where the content will stand.', None),
 'carousel': ('Carousel', 'organism', 'Things and people', 'Cards or images in a row, part of them out of view.', None),
 'kanban': ('Kanban board', 'organism', 'Data', 'Columns of states, with the things of each state as cards.', None),
 'accordion': ('Accordion', 'organism', 'Words', 'Lines that open to show their text.', None),
 'panel': ('Panel', 'organism', 'Frame', 'A column beside the work with the facts or settings of the chosen thing.', None),
 'document': ('Document', 'organism', 'Words', 'A sheet as it is printed or sent: an invoice, a receipt, a letter.', None),
 'card-grid': ('Card grid', 'organism', 'Things and people', 'Cards of equal rank, side by side.', None),
 'stat-row': ('Stat row', 'organism', 'Data', 'Several stats side by side, read as one line.', None),
 'timeline': ('Timeline', 'organism', 'Data', 'Things in the order of time, along one line.', None),
 'tree': ('Tree', 'organism', 'Data', 'Things inside things, with levels that open.', None),
 'feed': ('Feed', 'organism', 'Words', 'Posts or events, the newest first.', None),
 'conversation': ('Conversation', 'organism', 'Words', 'Messages of two or more, in order.', None),
}
OLDK = {v[4]: k for k, v in COMPONENTS.items() if v[4]}
OLDK['article'] = 'text-block'
# the readers' own words for a component that had no name yet
OTHER = {'kanban': 'kanban board|board column|order board', 'accordion': 'accordion|faq list|disclosure', 'gallery': 'photo grid|photo gallery|image grid|image gallery|thumbnail strip', 'carousel': 'image carousel|carousel', 'pagination': 'pagination|dot pager|carousel control', 'panel': 'filter panel|config panel|design panel|detail panel|side panel|stats panel', 'document': 'document page|invoice document|quote document|receipt|page preview', 'skeleton': 'loading block|loading lines|loading skeleton', 'status-bar': 'foot strip|status bar|status line|source line|credit line', 'floating-button': 'floating button|floating action|chat button', 'time-scrubber': 'time scrubber|timeline scrubber|year scrubber|scroll rail', 'color-picker': 'colour picker|color picker|swatch picker', 'stepper': 'timeline|tool step|progress ticks', 'logo-row': 'logo wall|logo line|backer line', 'section': 'section', 'user': 'turn banner', 'alert': 'live pill|live activity pill'}
OLDK.update({'other:' + w: k for k, v in OTHER.items() for w in v.split('|')})
LEVELS = [('atoms', 'Atoms', 'One piece that cannot be split: a title, an icon, a button.'), ('molecules', 'Molecules', 'A few atoms that do one job together: a stat, a field, a card.'), ('organisms', 'Organisms', 'A block with several jobs, or a set of like things: a chart, a table, a side navigation.'), ('templates', 'Templates', 'How the organisms share a screen, with no content yet.'), ('pages', 'Pages', 'A real screen: a template with the content of one product.')]
LAYOUT_LEVEL = {'frames': 'templates', 'arrangements': 'templates', 'pages': 'templates', 'sites': 'templates', 'sizes': 'templates', 'special': 'templates', 'views': 'organisms', 'bands': 'organisms', 'layers': 'organisms'}
# every drawn pattern of the screen list is a layout of one component: component id -> pattern ids
PATTERNS = {'list': 'v-lines v-rows v-sections v-index v-check v-swipe-rows v-log v-files v-rank v-queue v-transfer', 'code-block': 'v-code', 'table': 'v-table v-table-wide v-table-groups v-table-tree v-table-detail v-sheet v-pivot v-matrix-ticks', 'description-list': 'v-pairs b-sum',
 'card-grid': 'v-cards v-wide-cards v-variants b-posts b-people b-goods b-kinds', 'gallery': 'v-thumbs v-quilt v-strewn v-spines v-widen b-gallery', 'media': 'v-cover v-hotspots v-divider v-scrub', 'carousel': 'v-carousel v-deck', 'user': 'v-avatars', 'kanban': 'v-board v-board-lanes v-boxes',
 'chart': 'v-chart v-multiples v-shared-axis v-heat v-scatter v-two-scales v-units v-parts v-funnel v-sankey v-nest v-words', 'diagram': 'v-flow v-swim v-states v-exchange v-tables-joined v-org v-mind v-net', 'calendar': 'v-month v-week v-day v-agenda v-year v-people-time v-day-people v-load', 'timeline': 'v-history v-two-sided v-bars-time v-gantt v-trace b-dates',
 'feed': 'v-feed v-full-feed v-activity', 'conversation': 'v-bubbles v-thread b-comments', 'tree': 'v-tree', 'map': 'v-pins v-map-list v-route v-areas v-seats b-map', 'stat-row': 'v-figures b-numbers', 'progress': 'v-meters', 'choice': 'v-pick-cards', 'pagination': 'v-pages',
 'hero': 'b-hero-center b-hero-left b-hero-split b-hero-under b-hero-full b-hero-field b-hero-list', 'page-header': 'b-title', 'alert': 'b-announce l-toast l-cookie', 'logo-row': 'b-logos b-badges', 'quote': 'b-quote b-quotes', 'section': 'b-features-grid b-features-rows b-features-bento b-showcase b-tabs b-steps b-code b-connect b-compare b-words b-case b-countdown b-call b-signup-band b-stores', 'pricing-card': 'b-plans b-plan-table', 'accordion': 'b-questions', 'site-footer': 'b-foot b-foot-small',
 'dialog': 'l-dialog l-confirm l-form-dialog l-big-dialog l-full l-sheet l-actions l-tall l-command l-large-picture l-offer l-helper', 'panel': 'l-side l-side-stays l-filter-panel l-basket l-notices l-terminal', 'popover': 'l-popover l-near l-lookup l-marks', 'tooltip': 'l-tip', 'menu': 'l-menu l-wide-menu l-context', 'toolbar': 'l-selection-bar', 'player': 'l-pip'}
PARENT = {i: k for k, v in PATTERNS.items() for i in v.split()}
# ---- the one naming convention: level-component-variant ----
# full name (folders, design files, this tool): organism-chart-bars-title-on-top · class in code: o-chart--bars-title-on-top · a piece inside: o-chart__title
PREFIX = {'atom': 'a', 'molecule': 'm', 'organism': 'o', 'template': 't', 'page': 'p'}
# atoms are components with variants too: atom id -> (component, variant)
ANAME = dict([(k, ('text', v)) for k, v in dict(eyebrow='eyebrow', title='title', scope='scope', subtitle='subtitle', name='name', body='body', label='label', value='value', unit='unit', delta='delta', compare='comparison', caption='caption', time='time', count='count', total='total', price='price', crumb='crumb', hint='hint', help='help', error='error', key='shortcut', link='link').items()] + [('old-price', ('text', 'old-price')), ('column-head', ('text', 'column-head'))]
 + [(k, (k, '')) for k in ('icon', 'logo', 'avatar', 'flag', 'dot', 'tag', 'badge', 'stars', 'grip', 'chevron', 'divider', 'legend', 'callout', 'spacer')] + [('avatar-group', ('avatar', 'group')), ('tags', ('tag', 'set')), ('close', ('icon', 'close')), ('more', ('icon', 'more'))]
 + [('image', ('image', 'photo')), ('video', ('image', 'video')), ('map', ('image', 'map')), ('illustration', ('image', 'illustration')), ('qr', ('image', 'qr'))]
 + [('plot-' + k, ('plot', v)) for k, v in dict(line='line', area='area', bars='bars', hbars='lying-bars', stack='stacked-bars', ring='ring', spark='sparkline', heat='heat', units='units', dots='dots', funnel='funnel', time='time-bars', flow='flow', radar='radar', gauge='gauge', candles='candles').items()] + [('axis-x', ('axis', 'bottom')), ('axis-y', ('axis', 'left')), ('axis-right', ('axis', 'right')), ('progress-bar', ('progress', 'bar')), ('progress-ring', ('progress', 'ring'))]
 + [('button-primary', ('button', 'primary')), ('button', ('button', 'secondary')), ('icon-button', ('button', 'icon')), ('button-group', ('button', 'group')), ('play', ('button', 'play')), ('tab', ('button', 'tab')), ('segment', ('button', 'segment')), ('select', ('input', 'select')), ('search', ('input', 'search')), ('input', ('input', 'line')), ('textarea', ('input', 'area')), ('checkbox', ('input', 'checkbox')), ('radio', ('input', 'radio')), ('switch', ('input', 'switch')), ('slider', ('input', 'slider')), ('pager', ('button', 'pager')), ('day-cell', ('button', 'day'))])
AGROUP = {'text': 'Text', 'button': 'Button', 'input': 'Input', 'image': 'Image', 'plot': 'Plot', 'axis': 'Axis', 'progress': 'Progress'}
TKIND = {'frames': 'frame', 'arrangements': 'arrangement', 'pages': 'screen', 'sites': 'site', 'sizes': 'width', 'special': 'device'}
def slug(t):
    import re, unicodedata
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t.lower()).encode('ascii', 'ignore').decode()).strip('-')
STOP = {'at', 'the', 'its', 'it', 'on', 'in', 'a', 'an', 'of', 'with', 'to', 'and', 'or', 'is', 'are', 'them', 'that', 'for', 'by', 'each', 'their'}
def short(t): return '-'.join(w for w in slug(t).split('-') if w not in STOP) or slug(t)
def within(t, comp):
    """the layout part of a name, without the words of its component: Table with nested lines -> nested-lines"""
    C = set(comp.split('-')) | {w + 's' for w in comp.split('-')}; return '-'.join(w for w in short(t).split('-') if w not in C) or 'plain'
def full(level, comp, var=''): return '-'.join(x for x in (level, comp, var) if x)
def cls(level, comp, var=''): return PREFIX[level] + '-' + comp + ('--' + var if var else '')
def elem(level, comp, atom): c, v = ANAME[atom]; return '%s-%s__%s' % (PREFIX[level], comp, v if v and c == 'text' else '-'.join(x for x in (c, v) if x))
