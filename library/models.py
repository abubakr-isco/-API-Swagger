from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=120, help_text="Полное имя автора")
    biography = models.TextField(blank=True, help_text="Краткая биография автора")

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200, help_text="Название книги")
    author = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,
        related_name="books",
        help_text="ID автора книги",
    )
    published_year = models.PositiveSmallIntegerField(help_text="Год публикации")
    description = models.TextField(blank=True, help_text="Краткое описание книги")

    def __str__(self):
        return self.title
