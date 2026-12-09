from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Author",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(help_text="Полное имя автора", max_length=120)),
                ("biography", models.TextField(blank=True, help_text="Краткая биография автора")),
            ],
        ),
        migrations.CreateModel(
            name="Book",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(help_text="Название книги", max_length=200)),
                ("published_year", models.PositiveSmallIntegerField(help_text="Год публикации")),
                ("description", models.TextField(blank=True, help_text="Краткое описание книги")),
                ("author", models.ForeignKey(help_text="ID автора книги", on_delete=django.db.models.deletion.PROTECT, related_name="books", to="library.author")),
            ],
        ),
    ]
