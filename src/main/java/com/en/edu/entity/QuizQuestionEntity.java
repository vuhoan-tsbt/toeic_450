package com.en.edu.entity;


import com.en.edu.utils.RoleEnum;
import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "quiz_questions_entity")
@Data
@EqualsAndHashCode(callSuper = true)
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class QuizQuestionEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @OneToOne
    @JoinColumn(name = "quiz_id")
    private QuizEntity quiz;


    @Column(length = 5000)
    private String questionText;

    @Enumerated(EnumType.STRING)
    private RoleEnum.QuestionType questionType;
}
