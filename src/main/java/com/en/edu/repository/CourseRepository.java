package com.en.edu.repository;

import com.en.edu.entity.CourseEntity;
import com.en.edu.model.dto.CourseListDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.Optional;


@Repository
public interface CourseRepository extends JpaRepository<CourseEntity, Integer> {

    @Query("select new com.en.edu.model.dto.CourseListDto(ce.id " +
            " ,ce.title " +
            " ,ce.description" +
            " ,ce.price  " +
            " ,ce.status) from  CourseEntity ce " +
            " where (:title is null or lower(ce.title) like lower(concat('%', :title, '%'))) " +
            " and (:status is null or ce.status = :status)" +
            " and ce.isDeleted = 0" +
            " order by ce.id desc ")
    Page<CourseListDto> getListCourse(String title, String status, Pageable pageable);

    @Query("select c from CourseEntity c where c.title =:title and c.isDeleted = 0")
    CourseEntity getByTitle(String title);

    @Query("select c from CourseEntity c where c.id =:id and c.isDeleted = 0")
    Optional<CourseEntity> getByIdCourse(Integer id);

}
