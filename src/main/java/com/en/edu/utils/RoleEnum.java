package com.en.edu.utils;


import lombok.AllArgsConstructor;
import lombok.Getter;

public class RoleEnum {

    @Getter
    public enum Role {
        STUDENT("STUDENT","STUDENT"),
        TEACHER("TEACHER","TEACHER"),
        PARENTS("PARENTS","PARENTS"),
        ADMIN("ADMIN","ADMIN"),
        SUPPORT("SUPPORT","SUPPORT");
        private final String code;
        private final String display;

        Role(String code, String display) {
            this.code = code;
            this.display = display;
        }

    }

    @Getter
    @AllArgsConstructor
    public enum ContentType {
        VIDEO("VIDEO"),
        TEXT("TEXT"),
        QUIZ("QUIZ")
        ;
        private final String code;
    }

    @Getter
    public enum QuestionType {
        SINGLE,
        MULTI,

    }
}
