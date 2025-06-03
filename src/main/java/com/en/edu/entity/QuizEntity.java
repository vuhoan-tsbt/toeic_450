package com.en.edu.entity;


import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "quizzes_entity")
@Data
@EqualsAndHashCode(callSuper = true)
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class QuizEntity  extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @OneToOne
    @JoinColumn(name = "lesson_id")
    private LessonEntity lesson;


    @Column(length = 500)
    private String title;
}
