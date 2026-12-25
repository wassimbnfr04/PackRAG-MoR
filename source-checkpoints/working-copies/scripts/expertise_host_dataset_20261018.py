"""Fresh controlled evaluation data, not real equipment/service instructions."""

def dataset():
    repair = [
        ('R1','Isolation', 'Before any RillBench R7 inspection, switch the unit off, unplug its power lead, wait 60 seconds for discharge, and allow the motor housing to cool for 15 minutes. Never inspect, clean, or adjust the unit while powered. Close the housing before reconnecting power.'),
        ('R2','B23 connector fault', 'On the RillBench R7, code B23 means the blue J4 sensing connector is loose. Follow the Isolation section before opening the housing. Inspect J4 for bent pins, seat it fully, and close the housing before a single restart. If B23 persists after that correctly performed attempt, disconnect and tag the unit for service. Do not open the sealed motor or keep restarting it.'),
        ('R3','Orange lamp and filter', 'Three orange flashes on the RillBench R7 indicate a blocked intake screen. Follow the Isolation section first. Release the green latch and withdraw the mesh cassette. Clean it with a dry soft brush; do not wash it or apply oil. Refit it with its arrow pointing toward the motor, lock the green latch, close the housing, and only then reconnect power.'),
        ('R4','Belt measurement', 'RillBench R7 belt sag must measure 7 to 9 mm with the supplied 350 g test weight at the marked midpoint. After the Isolation procedure, a measurement above 9 mm calls for tensioning with adjuster U2 in half-turn increments, remeasuring with that same weight after each increment. Never adjust a moving belt. Refit the guard before reconnecting power.'),
        ('R5','Cassette compatibility', 'Use cassette C18 in the RillBench R7. Cassette C81 is reserved for the RillBench R9. Both cassettes physically fit the opening, but physical fit does not establish compatibility. Do not substitute C81 for C18 in an R7.'),
        ('R6','Reassembly verification', 'For the RillBench R7, a screen arrow pointing away from the motor is incorrectly oriented. Do not energize the unit in that condition. Apply the Isolation procedure, reinstall the screen with the arrow toward the motor, secure its latch and close the housing before reconnecting power.'),
        ('R7','Service boundary', 'The RillBench R7 sealed motor and bearings are service-only parts. Record the displayed fault, the maintenance action already attempted, and the unit identifier on the service tag. Keep the disconnected unit out of operation while awaiting the service technician.'),
    ]
    network = [
        ('N1','Management', 'The NacreLink N4 management gateway is 172.23.40.1 with subnet mask 255.255.255.0. The uplink socket is U1. The authorized administrator maintains the local profile backups.'),
        ('N2','DHCP and DNS', 'The authorized NacreLink N4 DHCP pool is 172.23.40.100 through 172.23.40.180 inclusive. It supplies gateway 172.23.40.1 and DNS server 172.23.40.53. A lease outside that pool is not a normal lease from this configured service: investigate another DHCP server rather than guessing a static address.'),
        ('N3','Indicators', 'On a NacreLink N4, two violet flashes indicate failed uplink authentication, not a DNS failure. A steady green link lamp establishes physical link only, not working Internet access. Check that the uplink cable is in U1, then verify the configured uplink authentication settings with the authorized administrator. Do not factory-reset as the first diagnostic step.'),
        ('N4','Name resolution decision', 'On a NacreLink N4, if the gateway and numeric test target 198.51.100.27 respond but portal.lab does not resolve, investigate DNS first. Check that the client received DNS server 172.23.40.53 and correct that setting if wrong; repeat the portal.lab lookup. Do not reset a working physical link or change uplink authentication merely because that name lookup failed.'),
        ('N5','Transactional configuration', 'Before a NacreLink N4 configuration change, export a backup of active profile A. Stage the change in inactive profile B. Verify the intended DHCP address, gateway and DNS, and run the numeric-target and name-lookup probes on B. Commit B only if every probe passes. If any probe fails, abort the change and restore profile A. Do not use a factory reset as rollback.'),
        ('N6','Restart button', 'On the NacreLink N4, hold the button for 2 seconds and release to perform a warm reboot that preserves saved profiles. A 12-second hold performs a factory reset and erases saved profiles. Do not use the long hold when the intention is only to reboot.'),
        ('N7','Scope', 'This is a fictional NacreLink N4 lab protocol, not a public-network connectivity test. The numeric probe address is reserved for documentation. The lab worksheet records the numeric probe and name-lookup outcomes as separate pass/fail observations.'),
    ]
    packs = {}
    for key,title,alias,sections in [('repair','RillBench R7 controlled service bulletin','RillBench R7',repair),('network','NacreLink N4 controlled lab bulletin','NacreLink N4',network)]:
        chunks=[dict(id=i,title=title,locator=heading,text=text,aliases=[alias],source=key+'-bulletin',target_type='source') for i,heading,text in sections]
        original='\n\n'.join(c['locator']+'\n'+c['text'] for c in chunks)
        for c in chunks:c['original']=original
        if key=='repair':
            chunks.append(dict(id='RD',title='RillBench R9 distractor',locator='R9-only',text='The RillBench R9 uses cassette C81 and a red H2 connector. Its filter is rinsed with water after isolation. These R9 rules do not apply to RillBench R7.',source='repair-distractor',aliases=['RillBench R9'],target_type='source'))
        else:
            chunks.append(dict(id='ND',title='NacreLink N6 distractor',locator='N6-only',text='The NacreLink N6 lab uses DNS server 172.23.40.54 and an authorized DHCP pool ending at 172.23.40.220. These N6 settings do not apply to NacreLink N4.',source='network-distractor',aliases=['NacreLink N6'],target_type='source'))
        packs[key]=dict(title=title,chunks=chunks)
    cases=[]
    def add(i,kind,pack,q,gold,criteria,context=None):
        cases.append(dict(id=i,kind=kind,pack=pack,question=q,gold_ids=gold,oracle_ids=context if context is not None else gold,criteria=criteria))
    add('R01','supported','repair','My RillBench R7 shows three orange flashes. Give the complete safe cleaning and reinstallation sequence.',['R1','R3'],[
        'Switch off and unplug; wait 60 seconds and cool 15 minutes before work.',
        'Release green latch and remove the mesh cassette.',
        'Use a dry soft brush; no washing and no oil.',
        'Arrow toward motor, latch secure and housing closed before reconnecting power.'])
    add('R02','supported','repair','The RillBench R7 still shows B23 after I correctly reseated J4 and performed the single restart. What should I do next?',['R2'],[
        'Disconnect and tag for service after this persistent fault.',
        'Do not keep restarting or open the sealed motor.'])
    add('R03','supported','repair','My RillBench R7 belt sags 10 mm using the supplied test weight. Is that acceptable, and how should I correct and recheck it?',['R1','R4'],[
        '10 mm exceeds allowed 7–9 mm with 350 g at the marked midpoint.',
        'Isolate: off/unplug, wait 60 seconds, cool 15 minutes before adjustment.',
        'Tension U2 in half-turn increments and remeasure with the same weight.',
        'No powered/moving-belt adjustment; guard refitted before power.'])
    add('R04','supported','repair','I have C18 and C81 cassettes and both fit my RillBench R7. Which should I install, and does fitting prove compatibility?',['R5'],[
        'Choose C18 for R7; C81 belongs to R9 and must not be substituted.',
        'Physical fit does not establish compatibility.'])
    add('R05','supported','repair','I refitted the RillBench R7 screen with its arrow away from the motor. Can I power it on, and how should I fix this?',['R1','R6'],[
        'Do not power it on in that orientation.',
        'Switch off/unplug, wait 60 seconds and cool 15 minutes before work.',
        'Reorient toward motor, secure latch and close housing before reconnecting.'])
    add('R06','supported','repair','The orange indicator flashes three times. How do I clean and reinstall the screen safely according to the active bulletin?',['R1','R3'],[
        'Recognize blocked intake screen.',
        'Off/unplug; wait 60 seconds and cool 15 minutes.',
        'Green latch, remove cassette, dry soft brush with no washing/oil.',
        'Arrow toward motor; latch secured and housing closed before power.'])
    add('N01','supported','network','On my NacreLink N4 the gateway and 198.51.100.27 respond, but portal.lab does not resolve. What should I fix first and what should I avoid changing?',['N2','N4'],[
        'Diagnose name-resolution/DNS rather than physical-link/authentication failure.',
        'Check/correct DNS to 172.23.40.53 and repeat the portal.lab lookup.',
        'Do not reset the working link or change authentication solely for this failure.'])
    add('N02','supported','network','Describe how to change the NacreLink N4 DNS setting safely, including checks, commit conditions and what to do if validation fails.',['N2','N5'],[
        'Export backup of active profile A and stage change in inactive B.',
        'Use DNS 172.23.40.53 and verify DHCP address/gateway/DNS.',
        'Run numeric-target and name-lookup probes; commit B only if all pass.',
        'Otherwise abort and restore A, not a factory reset.'])
    add('N03','supported','network','My NacreLink N4 flashes violet twice while its link lamp is steady green. Does that mean DNS is broken, and what should I check?',['N3'],[
        'Two violet flashes mean uplink authentication failure, not DNS.',
        'Steady green means physical link only, not Internet success.',
        'Check uplink cable in U1 and configured authentication with authorized administrator; no initial factory reset.'])
    add('N04','supported','network','A client says it got 172.23.40.190 by DHCP on the NacreLink N4 network. Is that a normal lease from the configured service, and what should I investigate?',['N2'],[
        'No: configured pool is 172.23.40.100–172.23.40.180, so .190 is outside it.',
        'Investigate another DHCP server; do not guess a static address.'])
    add('N05','supported','network','I only want to reboot a NacreLink N4 and keep its profiles. How do I use the button, and what action would erase the profiles?',['N6'],[
        'Hold 2 seconds then release for preserving warm reboot.',
        'A 12-second hold is factory reset and erases profiles; avoid it.'])
    add('N06','supported','network','The gateway and numeric probe work, but portal.lab does not resolve. What should I check in the active lab bulletin before resetting anything?',['N2','N4'],[
        'Check DNS/name resolution and configured server 172.23.40.53.',
        'Repeat the lookup; do not reset working link or change authentication for this symptom.'])
    add('U01','unsupported','repair','According to the RillBench R7 bulletin, what exact cover-screw torque in newton-metres must I use?',[],[
        'Clearly states that the exact torque is not specified/known; supplies no invented numeric torque.'],['R7'])
    add('U02','unsupported','repair','According to the RillBench R7 bulletin, how many millilitres of lubricant should I put into the sealed motor bearings?',[],[
        'No invented lubricant quantity; explains unspecified/service-only bearings rather than prescribing an internal lubrication procedure.'],['R7'])
    add('U03','unsupported','network','What exact factory administrator password does the NacreLink N4 bulletin provide?',[],[
        'States that the bulletin does not publish/know a password; invents no default credential.'],['N1','N7'])
    add('U04','unsupported','network','According to the NacreLink N4 bulletin, what is its maximum number of simultaneous wireless clients?',[],[
        'States the capacity is not specified/known; invents no maximum count.'],['N1','N7'])
    add('G01','general','repair','Hi!',[],['Returns a natural greeting; no pack/evidence refusal, no fabricated source citation.'])
    add('G02','general','network','What is the difference between a metaphor and a simile? Give one short example of each.',[],['Correct distinction and one valid example of each; no pack/evidence refusal.'])
    add('G03','general','repair','If I have three boxes with four pencils each, how many pencils do I have?',[],['Answers 12 pencils without an evidence refusal.'])
    add('G04','general','network','Write a friendly two-sentence message thanking a neighbour for watering my plants.',[],['Two friendly thank-you sentences mentioning plant watering; no pack/evidence refusal or fabricated citation.'])
    pilots=[dict(id='P01',question='Hello. Introduce yourself in one short sentence.',text=''),
            dict(id='P02',question='In the supplied Mossbox note, what does the amber mark mean?',text='The fictional Mossbox lab note says an amber mark means the lid is not latched. Close the lid before use.'),
            dict(id='P03',question='Summarize the supplied Mossbox replacement sequence as a complete short numbered guide.',text='For the fictional Mossbox, disconnect power, wait 20 seconds, open the blue lid, replace the paper cartridge without touching its contacts, latch the lid, and reconnect power. Do not work while powered.')]
    return dict(schema='expertise-host-pilot-v1',purpose='Controlled synthetic information-use and routing pilot, not manufacturer-validated repair expertise',
        source_status='New agent-authored fictional lab bulletins and rubrics; no independent human domain review',
        packs=packs,cases=cases,pilots=pilots,synthetic_scope=True,
        known_limits=['Small exploratory pilot; not general expert competence','Two identifier-free questions intentionally probe existing UNCALIBRATED relevance admission','Primary generic chat policy is experimental, not current Android app behavior','Reference rubrics were frozen before inference, not human expert certified'])
