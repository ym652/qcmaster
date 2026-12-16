
import fitz
import os

for pdf_path in os.listdir("pdfs"):
    if not pdf_path.lower().endswith(".pdf"):
        continue

    pdf_path = os.path.join("pdfs", pdf_path)
    
    # Créer le dossier de destination
    base = os.path.splitext(pdf_path)[0]
    output_dir = base + "_images"
    os.makedirs(output_dir, exist_ok=True)

    doc = fitz.open(pdf_path)

    image_count = 0
    extracted_xrefs = set()

    import fitz

    for i, page in enumerate(doc):
        print(f"\nPAGE {i+1}")
        print("get_images :", page.get_images(full=True))
        print("get_image_info :", page.get_image_info(xrefs=True))

        blocks = page.get_text("dict")["blocks"]
        print("Blocs image :", sum(b["type"] == 1 for b in blocks))


    for page in doc:
        for img in page.get_images(full=True):
            print("IMAGE")
            xref = img[0]

            # Éviter d'extraire plusieurs fois la même image
            if xref in extracted_xrefs:
                continue

            extracted_xrefs.add(xref)

            try:
                image = doc.extract_image(xref)
                ext = image["ext"]

                image_count += 1
                filename = f"{base}_image{image_count}.{ext}"
                output_path = os.path.join(output_dir, filename)

                with open(output_path, "wb") as f:
                    f.write(image["image"])

            except Exception as e:
                print(f"Erreur extraction image xref {xref}: {e}")

    doc.close()
    print(base + f" : {image_count} images extraites vers {output_dir}")
