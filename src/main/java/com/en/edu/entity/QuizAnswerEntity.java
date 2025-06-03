package com.en.edu.entity;


import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "quiz_answers_entity")
@Data
@EqualsAndHashCode(callSuper = true)
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class QuizAnswerEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne
    @JoinColumn(name = "quiz_quest_id")
    private QuizQuestionEntity question;

    private String answerText;

    private Boolean isCorrect;
}
