from database import engine, SessionLocal, Base
from models import Post, Comment


def init_db():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    if db.query(Post).count() == 0:
        post1 = Post(
            title="Моя первая публикация",
            content="Это первая публикация в нашем блоге. Здесь можно делиться своими мыслями и историями.",
            author="Анна"
        )

        post2 = Post(
            title="Почему я люблю программирование",
            content="Программирование помогает создавать интересные проекты и решать разные задачи.",
            author="Максим"
        )

        post3 = Post(
            title="Мой учебный день",
            content="Сегодня я изучал Python и узнал много нового.",
            author="Анна"
        )

        db.add_all([post1, post2, post3])
        db.commit()

        comment1 = Comment(
            post_id=post1.id,
            content="Очень интересная публикация!",
            author="Максим"
        )

        comment2 = Comment(
            post_id=post2.id,
            content="Мне тоже нравится программирование!",
            author="Анна"
        )

        db.add_all([comment1, comment2])
        db.commit()

    db.close()


if __name__ == "__main__":
    init_db()