from retseptid_veebileht_varu import app, db, Retseptid, Dieedid, Koostisosad, Retsepti_koostisosad

def add_recipe():
    with app.app_context():

        while True:
            print("\n--- Uue retsepti lisamine ---")

            # Retsepti nime sisestamine
            nimi = input("Retsepti nimi: ").strip()

            if not nimi:
                print("Retsepti nimi ei saa olla tühi!")
                continue

            # Kontrollime, kas retsept on juba olemas
            existing_recipe = Retseptid.query.filter_by(
                nimi=nimi
            ).first()

            if existing_recipe:
                print("Sellise nimega retsept on juba olemas!")
                continue

            # Pildi ja juhiste sisestamine
            pilt = input(
                "Pildi asukoht (nt retseptid/karri.jpg): "
            ).strip()

            juhised = input(
                "Valmistamisõpetus: "
            ).strip()

            if not pilt or not juhised:
                print("Pilt ja valmistamisõpetus ei tohi olla tühjad!")
                continue

            # Loome uue retsepti
            recipe = Retseptid(
                nimi=nimi,
                pilt=pilt,
                juhised=juhised
            )

            db.session.add(recipe)
            db.session.flush()

            try:
                # Dieetide lisamine
                diets_input = input("\nDieedid komadega eraldatult (nt vegan,gluteenivaba): ")

                for diet_nimi in diets_input.split(","):
                    diet_nimi = diet_nimi.strip()

                    if not diet_nimi:
                        continue

                    diet = Dieedid.query.filter_by(
                        nimi=diet_nimi
                    ).first()

                    if diet is None:
                        diet = Dieedid(nimi=diet_nimi)
                        db.session.add(diet)
                        db.session.flush()

                    if diet not in recipe.dieedid:
                        recipe.dieedid.append(diet)

                # Koostisosade lisamine
                while True:
                    ingredient_nimi = input(
                        "\nKoostisosa nimi "
                        "(või 'valmis', et lõpetada): "
                    ).strip()

                    if ingredient_nimi.lower() == "valmis":
                        break

                    if not ingredient_nimi:
                        print("Koostisosa nimi ei saa olla tühi!")
                        continue

                    # Otsime koostisosa või loome uue
                    ingredient = Koostisosad.query.filter_by(
                        nimi=ingredient_nimi
                    ).first()

                    if ingredient is None:
                        ingredient = Koostisosad(
                            nimi=ingredient_nimi
                        )
                        db.session.add(ingredient)
                        db.session.flush()

                    # Küsime koguse
                    try:
                        kogus = float(input("Kogus: ").strip())

                        if kogus <= 0:
                            print("Kogus peab olema suurem kui 0!")
                            continue

                    except ValueError:
                        print("Kogus peab olema number!")
                        continue

                    uhik = input(
                        "Ühik (g, ml, tk jne): "
                    ).strip()

                    if not uhik:
                        print("Ühik ei tohi olla tühi!")
                        continue

                    # Seome koostisosa retseptiga
                    recipe_ingredient = Retsepti_koostisosad(
                        retsept=recipe,
                        koostisosa=ingredient,
                        kogus=kogus,
                        uhik=uhik
                    )

                    db.session.add(recipe_ingredient)

                # Salvestame retsepti, dieedid ja koostisosad
                db.session.commit()

                print(f"\nRetsept '{nimi}' lisati edukalt!")

            except Exception as e:
                db.session.rollback()
                print(f"\nViga retsepti lisamisel: {e}")
                continue

            # Kasutaja saab lisada järgmise retsepti
            again = input(
                "\nKas soovid lisada veel ühe retsepti? (jah/ei): "
            ).strip().lower()

            if again != "jah":
                print("Programmi töö lõpetatud.")
                break


if __name__ == "__main__":
    add_recipe()
