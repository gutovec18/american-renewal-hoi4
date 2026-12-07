"""Writes localisation/english/usar_nuremberg_l_english.yml. Run from the session root."""
L = []
def k(a, b): L.append(f' {a}:0 "{b}"')

k('USAR_nuremberg_category', 'The Nuremberg Trials')
k('USAR_nuremberg_category_desc', "Henry Stimson wants a trial: real charges, a real defense and a public record that no one can deny. Others want the Nazi leaders shot within six hours of capture. A court is harder, and it only works if the evidence is overwhelming and the world accepts that the tribunal is fair.\\n\\nEvidence: §Y[?USAR_evidence|0]§!/100   Legitimacy: §Y[?USAR_tribunal_legitimacy|0]§!/100\\n\\nAt the verdict, §Y60§! evidence and §Y50§! legitimacy mean justice is done. Below §Y30§! evidence, the world will call it §Rvictor's justice§!.")
DEC = [
 ('appoint_jackson', 'Appoint Robert H. Jackson', "A Supreme Court justice and a former Attorney General, Jackson will take leave from the Court to prosecute. Truman wants the best advocate in the country."),
 ('london_charter', 'The London Charter', "With the British, French and Soviets, define the court and three new crimes: crimes against peace, war crimes and crimes against humanity. 'I was only following orders' will be no defense."),
 ('captured_documents', 'Seize the German Archives', "The Reich recorded its crimes in its own files: orders, minutes, inventories, rail schedules. Teams follow the troops to save the paper before it burns."),
 ('film_the_camps', 'Film the Camps', "Eisenhower has seen Ohrdruf. He orders that everything be recorded now, because one day someone will claim that none of it happened. Army and OSS film crews will document every camp."),
 ('ashcan', 'Camp Ashcan', "Goring, Ribbentrop, Keitel, Donitz and fifty others are held in the Palace Hotel at Mondorf-les-Bains. Interrogators have months to take them apart."),
 ('choose_nuremberg', 'Hold the Trial at Nuremberg', "The Soviets want Berlin. But Nuremberg's Palace of Justice still stands with its prison attached, and the city of the party rallies is a fitting place for the reckoning."),
 ('open_trial', 'Open the International Military Tribunal', "Twenty-two defendants, four prosecuting nations and simultaneous translation into four languages. The trial will last almost a year."),
 ('doctors_trial', "The Doctors' Trial", "Twenty-three physicians and administrators who experimented on prisoners in the camps."),
 ('einsatzgruppen_trial', 'The Einsatzgruppen Trial', "The commanders of the mobile killing squads in the East. Their own reports count the dead."),
 ('industrialists_trials', "The Industrialists' Trials", "Krupp, Flick and IG Farben: the firms that armed the Reich with slave labor and built a factory at Auschwitz."),
 ('high_command_trial', 'The High Command Trial', "Field marshals and generals who passed on the Commissar Order and the Barbarossa decrees."),
 ('denazification', 'Denazification', "Decide how deeply to purge German public life of the Party's millions of members."),
]
for d, n, desc in DEC:
    k(f'USAR_nur_{d}', n); k(f'USAR_nur_{d}_desc', desc)
for n in (10, 15, 20): k(f'USAR_nur_legitimacy_{n}_tt', f'Tribunal legitimacy: §G+{n}§!')
for n in (15, 25): k(f'USAR_nur_evidence_{n}_tt', f'Evidence: §G+{n}§!')
k('USAR_nur_film_tt', 'Evidence: §G+20§!\\nTribunal legitimacy: §G+10§!')
k('USAR_nuremberg_unlock_tt', 'Unlocks the §YNuremberg Trials§! decisions.')
k('USAR_subsequent_trials_tt', 'Unlocks the §Ysubsequent Nuremberg trials§!.')

IDEAS = [
 ('nuremberg_principles', 'The Nuremberg Principles', 'The tribunal established that individuals answer for crimes of state. The world takes American leadership more seriously because of it.'),
 ('victors_justice', "Victor's Justice", 'The world remembers revenge, not a trial. The record is clouded and the moral authority of the victory is wasted.'),
 ('morgenthau_propaganda', 'The Morgenthau Plan', 'Goebbels has his best story of the war: the Americans mean to turn Germany into a potato field. Germans fight harder.'),
 ('fragebogen', 'The Fragebogen', '131 questions for every adult German. Thirteen million questionnaires, and the tribunals to review them.'),
 ('nuremberg_code', 'The Nuremberg Code', 'Ten principles for research on human beings, starting with voluntary consent.'),
]
for i, n, d in IDEAS:
    k(f'USAR_{i}', n); k(f'USAR_{i}_desc', d)
k('USAR_shared_tribunal', 'Shared Tribunal')
k('USAR_victors_justice_opinion', "Victor's Justice")

EVENTS = {
 '400': ('What Shall Be Done With Them?', "Treasury Secretary Morgenthau has a plan: shoot the leading Nazis as soon as they are identified, and strip Germany of its industry until it is a nation of farmers. War Secretary Stimson is appalled. He wants a trial: charges, evidence, defense counsel and a verdict that history will accept. The President must decide.", ["Try them before the world.", "Shoot them, and break Germany for good."]),
 '401': ('The Opening Statement', "Robert Jackson rises in the Palace of Justice. He tells the court that four great nations, flushed with victory and stung with injury, have stayed the hand of vengeance and submitted their captive enemies to the judgment of the law. It is, he says, one of the most significant tributes that Power has ever paid to Reason.", ["Let the record speak."]),
 '402': ('The Verdicts', '', ["The court has spoken."]),
 '403': ('Goring Cheats the Hangman', "Two hours before he was due to hang, Hermann Goring bit into a cyanide capsule that he had hidden from the guards for a year. The other ten condemned men were hanged before dawn in the prison gymnasium.", ["Investigate the guards."]),
 '405': ('The Nuremberg Code', "The Doctors' Trial is over: sixteen convicted and seven hanged. The judges set out ten principles for experiments on human beings. The first is that the voluntary consent of the human subject is absolutely essential.", ["Let it bind us too."]),
 '406': ('The Industrialists', "Alfried Krupp, Friedrich Flick and the directors of IG Farben stand convicted of plunder and slave labor. But Washington wants Europe rebuilt, and Europe cannot be rebuilt without the Ruhr. The High Commissioner is already being asked about clemency.", ["Full sentences. No exceptions.", "Europe needs German industry."]),
 '407': ('The Generals', "The High Command Trial has convicted eleven generals. Others are offering something the Army wants: their knowledge of the Red Army. Franz Halder has offered to write the history of the Eastern Front for the U.S. Army.", ["They answer for their orders.", "Their knowledge is worth having."]),
 '408': ("The Rocket Men's Past", "Our investigators have found what the Paperclip files leave out. The V-2 was built at Mittelwerk by prisoners from the Dora camp, and at least twelve thousand died there. Some of our new rocket scientists were Party members, and some were in the SS.", ["Rewrite the dossiers. We need them.", "Open an investigation."]),
 '409': ('Summary Justice', "The surviving Nazi leaders have been identified, and they have been shot. No court, no evidence, no record. Churchill and Stimson warn that the world will remember this as revenge, and some in Washington are having second thoughts.", ["It is done.", "Stop. Hold a trial after all."]),
 '410': ('Denazification', "There were eight million Party members. Each adult German must now fill in the Fragebogen: 131 questions about their past. Tribunals sort them into major offenders, offenders, lesser offenders, followers and the exonerated. It is thorough, and it is slow. Meanwhile Germany needs teachers, judges and engineers.", ["Do it thoroughly.", "Amnesty the followers. Build the new Germany."]),
}
for e, (t, d, opts) in EVENTS.items():
    k(f'usar.{e}.t', t)
    if d: k(f'usar.{e}.d', d)
    for i, o in enumerate(opts): k(f'usar.{e}.{"abc"[i]}', o)
k('usar.402.d_strong', "After 218 days of evidence, the verdicts: twelve sentenced to death, three to life imprisonment, four to prison terms, and three acquitted. The evidence was overwhelming, largely the Reich's own documents. The acquittals proved that this was a court and not a firing squad. The principle that individuals answer for the crimes of states is now law.")
k('usar.402.d_mixed', "The tribunal has handed down its verdicts. They are mostly convictions, and they rest more on testimony than on documents. Critics on both sides of the Atlantic call the process rushed. It is a verdict, but it is not the record history needed.")
k('usar.402.d_weak', "The verdicts have come, but the case was thin. Without documents or film, the prosecution relied on accusations that the defense could pick apart. Abroad and in Germany, people say the trial was the victors judging the vanquished.")

open('usa_rework/localisation/english/usar_nuremberg_l_english.yml', 'w', encoding='utf-8-sig').write('l_english:\n' + '\n'.join(L) + '\n')
print(len(L), 'lines')
