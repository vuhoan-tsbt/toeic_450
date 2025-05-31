package com.en.edu.entity;


import com.en.edu.utils.UserEnum;
import jakarta.persistence.*;
import jakarta.validation.constraints.NotNull;
import lombok.Data;
import lombok.EqualsAndHashCode;

@EqualsAndHashCode(callSuper = true)
@Data
@Entity
@Table(name = "course")
public class CourseEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(name = "title")
    private String title;

    @Column(name = "description")
    private String description;

    @Column(name = "price")
    private Float price;

    @Enumerated(value = EnumType.STRING)
    private UserEnum.StatusCourse status;

    // Deleted status
    @NotNull
    @Column(name = "is_deleted", nullable = false, columnDefinition = "smallint default 0 ")
    private int isDeleted = 0;
}
