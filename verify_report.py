import docx

doc = docx.Document('DIP_Mini_Project_Report.docx')
print('Sections:', len(doc.sections))
print('Paragraphs:', len(doc.paragraphs))
print('Tables:', len(doc.tables))

headings = [p.text for p in doc.paragraphs if p.text.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.'))]
print('\nHeadings found:')
for h in headings:
    print(' -', h[:80])

placeholders = []
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if 'Paste Snapshot' in p.text:
                    placeholders.append(p.text)

print(f'\nSnapshot Placeholders found ({len(placeholders)}):')
for pl in placeholders:
    print(' *', pl)

code_boxes = 0
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            if any('def ' in p.text for p in cell.paragraphs):
                code_boxes += 1
                func_names = [p.text for p in cell.paragraphs if p.text.startswith('def ')]
                print(f' Code Box {code_boxes}: {func_names}')

print(f'\nTotal functions in code blocks: {code_boxes}')
