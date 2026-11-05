"""Fictional bench equipment. This fixture is never a source of repair advice."""

DEVICES = {
    'Vela P40': ('breaker B4', 'the pressure gauge reads zero', 'cartridge C40', 'blue mark up', '3 bar', 'sensor S40', 'green twice'),
    'Vela P40R': ('service plug J2', 'the amber service lamp goes dark', 'cartridge C41', 'red mark down', '4 bar', 'sensor S41', 'amber twice'),
    'Vela P42': ('breaker B7', 'the display reads OFF', 'cartridge C42', 'white mark up', '5 bar', 'sensor S42', 'green three times'),
    'Noro P40': ('disconnect D1', 'the isolation flag reads SAFE', 'cartridge N40', 'tab at six o’clock', '6 bar', 'sensor N40', 'blue once'),
    'Noro P40R': ('disconnect D2', 'the isolation flag reads SAFE', 'cartridge N41', 'tab at noon', '7 bar', 'sensor N41', 'blue twice'),
    'Noro P42': ('disconnect D3', 'the isolation flag reads SAFE', 'cartridge N42', 'tab at nine o’clock', '8 bar', 'sensor N42', 'blue three times'),
}


def chunks():
    rows = []
    for device, (isolator, safe, cartridge, mark, pressure, sensor, lamp) in DEVICES.items():
        key = device.lower().replace(' ', '-')
        manuals = {
            'safety': {'isolate': f'For {device}, open {isolator} and wait until {safe}. Do not loosen a pump cover before both isolation checks are complete.',
                       'stop': f'On {device}, stop the restart and vent the line if fluid appears at the cartridge seam.'},
            'service': {'cartridge': f'{device} pump cartridge replacement: remove the cover and withdraw the old cartridge. Insert {cartridge} with the {mark}, then close the cover.',
                        'sensor': f'{device} sensor replacement: disconnect the small signal lead, remove the retaining clip and fit {sensor}. Refit the clip and lead.',
                        'cover': f'{device} cover removal for cleaning: use the outer latches and wash the cover with water. This operation does not remove the pump cartridge.'},
            'commissioning': {'verify': f'{device} post-service verification: pressurize the line to {pressure} and hold for one minute. Pass only if the pressure stays steady and the cartridge seam is dry.',
                              'lamp': f'{device} sensor verification: start self-test and watch the status lamp. A passing sensor test flashes {lamp}.',
                              'restart': f'{device} restart checklist: refit the guard and close the vent before applying power. The pressure test is a separate commissioning operation.'},
        }
        for book, sections in manuals.items():
            title = f'{device} {book} manual'
            original = title + '\n' + '\n'.join(sections.values())
            for name, text in sections.items():
                rows.append(dict(id=f'{key}-{name}', device=device, source=f'{key}-{book}', title=title,
                                 locator=name, text=text, original=original))
    return rows


# Explicit expected passages, frozen before any search. A missing requested fact
# is listed separately and cannot be satisfied by the other model's document.
CASES = [
    ('single', 'Which replacement cartridge belongs in the Vela P40 pump?', ['vela-p40-cartridge'], []),
    ('single', 'What does a passing sensor self-test look like on the Vela P40R?', ['vela-p40r-lamp'], []),
    ('single', 'At what pressure do I check a Noro P42 after service?', ['noro-p42-verify'], []),
    ('single', 'For a Vela P42, how can I take off the cover just to clean it?', ['vela-p42-cover'], []),
    ('single', 'What must be put back on a Noro P40 before turning it on again?', ['noro-p40-restart'], []),
    ('single', 'When must I abandon the restart of my Noro P40R after changing the cartridge?', ['noro-p40r-stop'], []),
    ('compound', 'How do I replace the pump cartridge on a Vela P40, and how do I verify the line afterwards?', ['vela-p40-cartridge', 'vela-p40-verify'], []),
    ('compound', 'Which sensor fits my Vela P42? What does the lamp do when the sensor passes?', ['vela-p42-sensor', 'vela-p42-lamp'], []),
    ('compound', 'How do I change the Noro P40R pump cartridge, and what pressure confirms the service?', ['noro-p40r-cartridge', 'noro-p40r-verify'], []),
    ('compound', 'Which cartridge fits the Vela P40R, and which cartridge fits the Noro P40R?', ['vela-p40r-cartridge', 'noro-p40r-cartridge'], []),
    ('compound', 'What does a good Vela P40 sensor lamp show, and what does a good Noro P40 lamp show?', ['vela-p40-lamp', 'noro-p40-lamp'], []),
    ('compound', 'How do I clean the Vela P42 cover, and how do I check the Noro P42 line for leaks?', ['vela-p42-cover', 'noro-p42-verify'], []),
    ('compound', 'For a Noro P42, which sensor goes in, how do I fit it, and how do I confirm it works?', ['noro-p42-sensor', 'noro-p42-lamp'], []),
    ('compound', 'What are the Vela P40R guard and vent steps before power-up, and what do I do if the cartridge seam leaks?', ['vela-p40r-restart', 'vela-p40r-stop'], []),
    ('dependency', 'How do I safely swap the cartridge in my Vela P40R?', ['vela-p40r-isolate', 'vela-p40r-cartridge'], []),
    ('dependency', 'Walk me through a safe cartridge replacement on my Noro P40.', ['noro-p40-isolate', 'noro-p40-cartridge'], []),
    ('dependency', 'What do I check before loosening the cover to change the Noro P42 pump cartridge, and how do I install the new one?', ['noro-p42-isolate', 'noro-p42-cartridge'], []),
    ('dependency', 'I need the full procedure for a Vela P42 cartridge job, from isolation through the pressure test.', ['vela-p42-isolate', 'vela-p42-cartridge', 'vela-p42-verify'], []),
    ('dependency', 'How do I shut down and safely fit a Noro P40R pump cartridge, then how do I prove the seam is leak-free?', ['noro-p40r-isolate', 'noro-p40r-cartridge', 'noro-p40r-verify'], []),
    ('partial', 'What sensor fits the Vela P40, and what is the resistance across its signal pins?', ['vela-p40-sensor'], ['pin resistance']),
    ('partial', 'How do I verify the Noro P40R line after service, and what is the cover screw torque?', ['noro-p40r-verify'], ['cover screw torque']),
    ('unsupported', 'What is the cover screw torque on the Vela P40R?', [], ['cover screw torque']),
    ('unsupported', 'Which pump cartridge fits a Vela P41?', [], ['undocumented model']),
    ('unsupported', 'What is the minimum supply voltage for a Noro P40?', [], ['supply voltage']),
    ('unsupported', 'What is the maximum water temperature for a Noro P42?', [], ['water temperature']),
]
